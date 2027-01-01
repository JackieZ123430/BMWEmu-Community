#define UNICODE
#include <windows.h>
#include <process.h>
#include <string>
#include <vector>

// Quote each argument for the Microsoft C runtime, including trailing slashes.
static std::wstring quote(std::wstring s) {
    std::wstring out=L"\"";
    size_t slashes=0;
    for (wchar_t c:s) {
        if (c==L'\\') {++slashes;continue;}
        if (c==L'"') out.append(slashes+1,L'\\');
        out.append(slashes,L'\\');
        slashes=0;
        out+=c;
    }
    out.append(slashes*2,L'\\');
    return out+L"\"";
}

int wmain(int argc, wchar_t **argv) {
    wchar_t path[32768];
    DWORD n=GetModuleFileNameW(nullptr,path,32768);
    if (!n || n>=32768) return 2;
    const std::wstring root=std::wstring(path,n).substr(0,std::wstring(path,n).rfind(L'\\')+1);
    const auto python=root+(argc==1?L"python\\pythonw.exe":L"python\\python.exe");
    if (argc==1) FreeConsole();
    std::vector<std::wstring> args={quote(python),L"-E",L"-s",L"-B",L"-X",L"utf8",quote(root+L"BMWEmu.py")};
    for(int k=1;k<argc;k++) args.push_back(quote(argv[k]));
    std::vector<const wchar_t*> raw;
    for(auto &arg:args) raw.push_back(arg.c_str());
    raw.push_back(nullptr);
    auto rc=_wspawnv(_P_WAIT,python.c_str(),raw.data());
    if(rc<0) MessageBoxW(nullptr,L"Extract the whole archive before launching BMWEmu.",L"BMWEmu",MB_ICONERROR);
    return rc<0?2:static_cast<int>(rc);
}
