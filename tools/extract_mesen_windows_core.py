"""Extract the pinned official Mesen 2.1.1 Windows core without launching a GUI."""
import argparse,hashlib,io,json,struct,zipfile
from pathlib import Path
PACKAGE='23ccc2bc060b663c68dad3a8c5d6da7d23a50f872d04f135bafa2b04ff7d5cbe'
CORE='65f69a7bdb25c35fdca77c9c73e71ef3e8ec233380204d94cfc0179933048c74'
BUILD='137ae7ce3bf3f539d007e2c4ef3cb3b6c97672a1'
def extract(package,output):
    assert hashlib.sha256(package.read_bytes()).hexdigest()==PACKAGE,'Unexpected official distribution'
    with zipfile.ZipFile(package) as archive:
        assert archive.testzip() is None
        executable=archive.read('Mesen.exe')
    end=executable.rfind(b'PK\x05\x06')
    assert end>=0
    # The embedded Dependencies.zip ends before executable EOF.
    with zipfile.ZipFile(io.BytesIO(executable[:end+22])) as deps:
        assert deps.testzip() is None
        assert deps.read('Internal/BuildSha.txt').decode()==BUILD
        binary=deps.read('MesenCore.dll')
    assert hashlib.sha256(binary).hexdigest()==CORE
    pe=struct.unpack_from('<I',binary,0x3c)[0]
    assert binary[:2]==b'MZ'and binary[pe:pe+4]==b'PE\0\0'and struct.unpack_from('<H',binary,pe+4)[0]==0x8664
    output.mkdir(parents=True,exist_ok=True);target=output/'MesenCore.dll'
    if target.exists():assert target.read_bytes()==binary,'Refusing to overwrite a different core'
    else:target.write_bytes(binary)
    return {'core_sha256':CORE,'package_sha256':PACKAGE,'source_commit':BUILD,'bytes':len(binary)}
def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('package',type=Path);ap.add_argument('--output',type=Path,required=True);args=ap.parse_args()
    result=extract(args.package,args.output)
    (args.output/'provenance.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result))
if __name__=='__main__':main()
