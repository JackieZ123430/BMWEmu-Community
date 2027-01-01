#define WIN32_LEAN_AND_MEAN
#define NOMINMAX
#define UNICODE
#define _UNICODE
#include <windows.h>
#include <shellapi.h>
#include <tmmintrin.h>
#include <cstdint>
#include <vector>
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cwchar>

// Read the existing K6 frame slot directly. The mapping is read-only.
// The aligned sequence is odd during publication. A torn frame never replaces the front buffer.
static constexpr size_t OFFSET = 131072, LIMIT = 8*1024*1024 - OFFSET - 64;
struct Frame { DWORD seq, width, height, format; double timestamp; uint64_t number; };
static_assert(sizeof(Frame)==32);
static const volatile Frame *frame;
static std::vector<DWORD> front, pending;
static DWORD displayed=0, width=0, height=0;
static double hz=0, copy_ms=0, age_ms=0;
static bool maximized=false, pinned=false;
static RECT previous;
static double now(){
    LARGE_INTEGER t;QueryPerformanceCounter(&t);return t.QuadPart/hz;
}
static bool readFrame(){
    DWORD seq=frame->seq;
    if(!seq || seq==displayed || (seq&1))return false;
    MemoryBarrier();
    DWORD w=frame->width,h=frame->height,c=frame->format;
    double stamp=frame->timestamp;
    if(!w || !h || w>8192 || h>4096 || (c!=3 && c!=4) || size_t(w)*h*c>LIMIT)return false;
    const BYTE *src=reinterpret_cast<const BYTE*>(const_cast<const Frame*>(frame))+64;
    auto start=now();
    size_t n=size_t(w)*h,i=0;
    pending.resize(n);
    // Native RGB24 or XBGR32 to GDI's BGRX32.
    const __m128i rgb=_mm_setr_epi8(2,1,0,-1,5,4,3,-1,8,7,6,-1,11,10,9,-1);
    const __m128i xbgr=_mm_setr_epi8(1,2,3,-1,5,6,7,-1,9,10,11,-1,13,14,15,-1);
    const __m128i mask=c==3?rgb:xbgr;
    for(;i+6<=n;i+=4){
        auto pack=_mm_loadu_si128(reinterpret_cast<const __m128i*>(src+i*c));
        _mm_storeu_si128(reinterpret_cast<__m128i*>(pending.data()+i),_mm_shuffle_epi8(pack,mask));
    }
    for(;i<n;i++){
        auto p=src+i*c;
        pending[i]=c==3 ? (p[0]<<16)|(p[1]<<8)|p[2] : (p[3]<<16)|(p[2]<<8)|p[1];
    }
    MemoryBarrier();
    if(frame->seq!=seq)return false;
    front.swap(pending);width=w;height=h;displayed=seq;
    double done=now();copy_ms=1000*(done-start);age_ms=1000*(done-stamp);
    return true;
}
static void fullscreen(HWND win){
    if(!maximized){
        GetWindowRect(win,&previous);
        MONITORINFO mi={sizeof(mi)};
        GetMonitorInfoW(MonitorFromWindow(win,MONITOR_DEFAULTTONEAREST),&mi);
        auto r=mi.rcMonitor;
        SetWindowLongPtrW(win,GWL_STYLE,WS_POPUP|WS_VISIBLE);
        SetWindowPos(win,nullptr,r.left,r.top,r.right-r.left,r.bottom-r.top,SWP_FRAMECHANGED|SWP_NOZORDER);
    }else{
        SetWindowLongPtrW(win,GWL_STYLE,WS_OVERLAPPEDWINDOW|WS_VISIBLE);
        SetWindowPos(win,nullptr,previous.left,previous.top,previous.right-previous.left,previous.bottom-previous.top,SWP_FRAMECHANGED|SWP_NOZORDER);
    }
    maximized=!maximized;
}
static LRESULT CALLBACK onMessage(HWND win,UINT msg,WPARAM key,LPARAM data){
    switch(msg){
    case WM_GETMINMAXINFO:
        reinterpret_cast<MINMAXINFO*>(data)->ptMinTrackSize={500,235};return 0;
    case WM_ERASEBKGND:return 1;
    case WM_LBUTTONDBLCLK:fullscreen(win);return 0;
    case WM_KEYDOWN:
        if(key==VK_ESCAPE){if(maximized)fullscreen(win);else DestroyWindow(win);}
        else if(key==VK_F11)fullscreen(win);
        else if(key=='T'){
            pinned=!pinned;
            SetWindowPos(win,pinned?HWND_TOPMOST:HWND_NOTOPMOST,0,0,0,0,SWP_NOSIZE|SWP_NOMOVE);
        }
        return 0;
    case WM_PAINT:{
        PAINTSTRUCT ps;
        HDC dc=BeginPaint(win,&ps);
        RECT r;GetClientRect(win,&r);
        if(width && height && r.right>0 && r.bottom>0 && ps.rcPaint.top<r.bottom){
            BITMAPINFO bi={};
            auto& h=bi.bmiHeader;
            h.biSize=sizeof(h);h.biWidth=width;h.biHeight=-LONG(height);
            h.biPlanes=1;h.biBitCount=32;h.biCompression=BI_RGB;
            double scale=std::min(double(r.right)/width,double(r.bottom)/height);
            int dw=int(width*scale+.5),dh=int(height*scale+.5);
            int x=(r.right-dw)/2,y=(r.bottom-dh)/2;
            SetStretchBltMode(dc,COLORONCOLOR);
            StretchDIBits(dc,x,y,dw,dh,0,0,width,height,front.data(),&bi,DIB_RGB_COLORS,SRCCOPY);
            ExcludeClipRect(dc,x,y,x+dw,y+dh);
        }
        FillRect(dc,&r,(HBRUSH)GetStockObject(BLACK_BRUSH));EndPaint(win,&ps);return 0;
    }
    case WM_DESTROY:PostQuitMessage(0);return 0;
    }
    return DefWindowProcW(win,msg,key,data);
}
int WINAPI wWinMain(HINSTANCE inst,HINSTANCE,LPWSTR,int){
    int argc=0;auto a=CommandLineToArgvW(GetCommandLineW(),&argc);
    if(argc<3 || wcsncmp(a[1],L"Local\\IDEmu_K6_",15))return 1;
    auto parent=OpenProcess(SYNCHRONIZE,FALSE,wcstoul(a[2],nullptr,10));
    auto map=OpenFileMappingW(FILE_MAP_READ,FALSE,a[1]);
    if(!parent || !map)return 2;
    auto data=(BYTE*)MapViewOfFile(map,FILE_MAP_READ,0,0,8*1024*1024);
    if(!data)return 3;
    frame=reinterpret_cast<const volatile Frame*>(data+OFFSET);
    LARGE_INTEGER f;QueryPerformanceFrequency(&f);hz=double(f.QuadPart);
    SetProcessDpiAwarenessContext(DPI_AWARENESS_CONTEXT_PER_MONITOR_AWARE_V2);
    const bool probe=argc==4 && !wcscmp(a[3],L"--probe");
    WNDCLASSW wc={};wc.style=CS_DBLCLKS|CS_HREDRAW|CS_VREDRAW;
    wc.lpfnWndProc=onMessage;wc.hInstance=inst;wc.lpszClassName=L"BMWEmuCluster";
    wc.hCursor=LoadCursor(nullptr,IDC_ARROW);
    RegisterClassW(&wc);
    HWND win=CreateWindowW(wc.lpszClassName,L"BMWEmu   /   仪表盘     ·     共享内存",WS_OVERLAPPEDWINDOW,
        CW_USEDEFAULT,CW_USEDEFAULT,1000,420,nullptr,nullptr,inst,nullptr);
    if(!win)return 4;
    if(!probe)ShowWindow(win,SW_SHOWNOACTIVATE);
    HANDLE timer=CreateWaitableTimerExW(nullptr,nullptr,2,TIMER_ALL_ACCESS);
    if(!timer)timer=CreateWaitableTimerW(nullptr,FALSE,nullptr);
    HANDLE handles[]={parent,timer};
    bool done=false;int read=0;double started=now();
    while(!done){
        MSG msg;
        while(PeekMessageW(&msg,nullptr,0,0,PM_REMOVE)){
            if(msg.message==WM_QUIT){done=true;break;}
            TranslateMessage(&msg);DispatchMessageW(&msg);
        }
        if(done)break;
        if(!IsIconic(win) && readFrame()){
            if(!probe){InvalidateRect(win,nullptr,FALSE);UpdateWindow(win);}
            else{
                char line[200];DWORD written;
                int n=sprintf_s(line,"%lu %lu %lu %.4f %.4f\n",displayed,width,height,copy_ms,age_ms);
                WriteFile(GetStdHandle(STD_OUTPUT_HANDLE),line,n,&written,nullptr);
                if(++read>=100)break;
            }
        }
        if(probe && now()-started>8)break;
        LARGE_INTEGER due;due.QuadPart=IsIconic(win)?-1200000:-20000;
        SetWaitableTimer(timer,&due,0,nullptr,nullptr,FALSE);
        if(MsgWaitForMultipleObjects(2,handles,FALSE,200,QS_ALLINPUT)==WAIT_OBJECT_0)break;
    }
    CloseHandle(timer);UnmapViewOfFile(data);CloseHandle(map);CloseHandle(parent);
    LocalFree(a);return probe && !read?5:0;
}
