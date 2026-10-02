"""Headless ctypes host for official MesenCore.dll; no GUI or system install.

Config layouts mirror Mesen2 Core/Shared/SettingTypes.h at tag 2.1.1.
This is a new Windows runner, never the historical Linux binary.
"""
import ctypes as C
import hashlib, os, pathlib, re, sys, time

class KeyMapping(C.Structure):
    _fields_ = [('keys', C.c_uint16 * 123)]
class KeyMappingSet(C.Structure):
    _fields_ = [('mappings', KeyMapping * 4), ('turbo', C.c_uint32)]
class ControllerConfig(C.Structure):
    _fields_ = [('keys', KeyMappingSet), ('type', C.c_int32)]
class Overscan(C.Structure):
    _fields_ = [('left', C.c_uint32), ('right', C.c_uint32), ('top', C.c_uint32), ('bottom', C.c_uint32)]
class SnesConfig(C.Structure):
    _fields_ = [('controllers', ControllerConfig * 10), ('region', C.c_int32),
        ('flags', C.c_bool * 9), ('overscan', Overscan), ('interpolation', C.c_int32),
        ('volumes', C.c_uint32 * 8), ('random', C.c_bool), ('strict', C.c_bool),
        ('ram', C.c_int32), ('spc_adjust', C.c_int32), ('before_nmi', C.c_uint32),
        ('after_nmi', C.c_uint32), ('gsu_speed', C.c_uint32), ('bsx_date', C.c_int64)]
class EmulationConfig(C.Structure):
    _fields_ = [('speed', C.c_uint32), ('turbo', C.c_uint32), ('rewind', C.c_uint32), ('runahead', C.c_uint32)]

def debug_config_type(root):
    header = pathlib.Path(os.getenv('RS1_MESEN_SETTING_TYPES', str(root/'mesen_2.1.1_source/Core/Shared/SettingTypes.h')))
    assert hashlib.sha256(header.read_bytes()).hexdigest()=='1306e63ae83878228a05de780bda0a935c61d96e8d48023be1c558a6a9ac2c15', 'Unexpected Mesen ABI header'
    text = header.read_text()
    body = text.split('struct DebugConfig\n{',1)[1].split('\n};',1)[0]
    assert 'enum class GbaDisassemblyMode : uint8_t' in text
    types = {'bool':C.c_bool,'uint32_t':C.c_uint32,'GbaDisassemblyMode':C.c_uint8}
    fields = [(name,types[t]) for t,name in re.findall(r'^\s*(bool|uint32_t|GbaDisassemblyMode)\s+(\w+)',body,re.M)]
    return type('DebugConfig',(C.Structure,),{'_fields_':fields})

def main():
    if len(sys.argv) != 4: raise SystemExit('usage: runner_windows.py ROM LUA TIMEOUT_SECONDS')
    root = pathlib.Path(__file__).resolve().parent
    dll_path = pathlib.Path(os.getenv('RS1_MESEN_CORE', str(root / 'official' / 'MesenCore.dll'))).resolve()
    assert hashlib.sha256(dll_path.read_bytes()).hexdigest()=='65f69a7bdb25c35fdca77c9c73e71ef3e8ec233380204d94cfc0179933048c74', 'Unexpected MesenCore.dll'
    dll_dir = os.add_dll_directory(str(dll_path.parent))
    core = C.WinDLL(str(dll_path))
    def api(name, result=None, args=()):
        fn = getattr(core, name); fn.restype = result; fn.argtypes = list(args); return fn
    init = api('InitDll')
    initialize = api('InitializeEmu', None, (C.c_char_p,C.c_void_p,C.c_void_p,C.c_bool,C.c_bool,C.c_bool,C.c_bool))
    pause = api('Pause'); set_snes = api('SetSnesConfig', None, (SnesConfig,))
    DebugConfig = debug_config_type(root)
    assert C.sizeof(SnesConfig)==10024 and C.sizeof(DebugConfig)==56 and C.sizeof(EmulationConfig)==16
    assert DebugConfig.ScriptAllowIoOsAccess.offset==48
    set_debug = api('SetDebugConfig', None, (DebugConfig,))
    set_config = api('SetEmulationConfig', None, (EmulationConfig,))
    load_rom = api('LoadRom', C.c_bool, (C.c_char_p,C.c_char_p))
    debugger = api('InitializeDebugger')
    load_script = api('LoadScript', C.c_int32, (C.c_char_p,C.c_char_p,C.c_char_p,C.c_int32))
    get_log = api('GetScriptLog', None, (C.c_int32,C.c_char_p,C.c_uint32))
    resume = api('Resume'); running = api('IsRunning', C.c_bool)
    stop_code = api('GetStopCode', C.c_int32); stop = api('Stop')
    release_debugger = api('ReleaseDebugger'); release = api('Release')
    home = pathlib.Path(os.getenv('RS1_MESEN_HOME', str(root / 'home'))).resolve(); home.mkdir(parents=True, exist_ok=True)
    rom, observer = (pathlib.Path(v).resolve() for v in sys.argv[1:3])
    init(); initialize(str(home).encode(),None,None,True,True,True,True)
    cfg = SnesConfig(); cfg.controllers[0].type = 1
    cfg.interpolation = 0  # Gauss (SettingTypes.h)
    cfg.volumes[:] = [100]*8; cfg.gsu_speed = 100; cfg.bsx_date = -1
    set_snes(cfg); set_config(EmulationConfig(0,300,100,0)); pause()
    if not load_rom(str(rom).encode(),None): release(); return 3
    debug = DebugConfig(); debug.ScriptAllowIoOsAccess = True; debug.ScriptTimeout = 10
    set_debug(debug); debugger()
    script_id = load_script(str(observer).encode(),str(observer).encode(),observer.read_bytes(),-1)
    if script_id < 0: release_debugger(); release(); return 4
    resume(); deadline = time.monotonic()+float(sys.argv[3])
    while running() and time.monotonic() < deadline: time.sleep(.02)
    log = C.create_string_buffer(65536); get_log(script_id,log,len(log))
    print(log.value.decode('utf-8',errors='replace'),end='')
    result = 124 if running() else stop_code()
    stop(); release_debugger(); release(); dll_dir.close()
    return result
if __name__ == '__main__': sys.exit(main())
