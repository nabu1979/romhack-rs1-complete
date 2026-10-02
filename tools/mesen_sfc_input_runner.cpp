#include "Shared/SettingTypes.h"
#include <chrono>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <sstream>
#include <string>
#include <thread>

extern "C" {
void InitDll();
void SetSnesConfig(SnesConfig config);
void SetEmulationConfig(EmulationConfig config);
void InitializeEmu(const char* homeFolder, void* windowHandle, void* viewerHandle,
                   bool softwareRenderer, bool noAudio, bool noVideo, bool noInput);
void Pause();
bool LoadRom(char* filename, char* patchFile);
void InitializeDebugger();
int LoadScript(char* name, char* path, char* content, int scriptId);
void GetScriptLog(int scriptId, char* outScriptLog, unsigned int maxLength);
void Resume();
bool IsRunning();
int GetStopCode();
void Stop();
void ReleaseDebugger();
void Release();
}

static std::string read_text(const std::string& path) {
  std::ifstream in(path, std::ios::binary);
  if(!in) throw std::runtime_error("cannot read script: " + path);
  std::ostringstream out;
  out << in.rdbuf();
  return out.str();
}

int main(int argc, char** argv) {
  if(argc != 4) {
    std::cerr << "usage: mesen_headless_runner ROM LUA TIMEOUT_SECONDS\n";
    return 2;
  }
  std::string rom = argv[1];
  std::string lua_path = argv[2];
  int timeout_seconds = std::stoi(argv[3]);
  std::string script = read_text(lua_path);
  const char* home_env = std::getenv("RS1_MESEN_HOME");
  if(!home_env) { std::cerr << "RS1_MESEN_HOME required\n"; return 2; }
  std::string home = home_env;

  InitDll();
  InitializeEmu(home.c_str(), nullptr, nullptr, true, true, true, true);
  SnesConfig snesConfig{};
  snesConfig.Port1.Type = ControllerType::SnesController;
  SetSnesConfig(snesConfig);
  EmulationConfig conf{}; conf.EmulationSpeed = 0; SetEmulationConfig(conf);
  Pause();
  if(!LoadRom(rom.data(), nullptr)) {
    std::cerr << "LoadRom failed\n";
    Release();
    return 3;
  }
  InitializeDebugger();
  int script_id = LoadScript(lua_path.data(), lua_path.data(), script.data(), -1);
  if(script_id < 0) {
    std::cerr << "LoadScript failed\n";
    ReleaseDebugger();
    Release();
    return 4;
  }
  Resume();

  const auto deadline = std::chrono::steady_clock::now() + std::chrono::seconds(timeout_seconds);
  while(IsRunning() && std::chrono::steady_clock::now() < deadline) {
    std::this_thread::sleep_for(std::chrono::milliseconds(20));
  }
  char script_log[65536] = {};
  GetScriptLog(script_id, script_log, sizeof(script_log));
  std::cout << script_log;
  int result = IsRunning() ? 124 : GetStopCode();
  Stop();
  ReleaseDebugger();
  Release();
  return result;
}
