/* Launch the adjacent private Python runtime, including from Unicode paths. */
#define UNICODE
#include <windows.h>
#include <wchar.h>

int WINAPI WinMain(HINSTANCE app, HINSTANCE prev, LPSTR args, int show) {
    WCHAR path[32768], command[32768];
    STARTUPINFOW si = {0};
    PROCESS_INFORMATION pi = {0};
    DWORD n = GetModuleFileNameW(NULL, path, 32768);
    if (!n || n > 32500) return 1;
    WCHAR *tail = wcsrchr(path, L'\\');
    if (!tail) return 1;
    wcscpy(tail + 1, L"runtime");
    BOOL test = lstrcmpA(args, "--self-test") == 0;
    wcscpy(command, L"\"");
    wcscat(command, path);
    wcscat(command, L"\\pythonw.exe\" -B reading-assist\\");
    wcscat(command, test ? L"smoke_qt.py" : L"desktop.py");
    si.cb = sizeof(si);
    if (!CreateProcessW(NULL, command, NULL, NULL, FALSE, 0, NULL, path, &si, &pi)) {
        MessageBoxW(NULL, L"Please extract the entire EarthMate folder first.", L"EarthMate", MB_ICONERROR);
        return 1;
    }
    CloseHandle(pi.hThread);
    WaitForSingleObject(pi.hProcess, INFINITE);
    DWORD result = 1;
    GetExitCodeProcess(pi.hProcess, &result);
    CloseHandle(pi.hProcess);
    if (result && !test)
        MessageBoxW(NULL, L"EarthMate failed to start. Please check the runtime folder.", L"EarthMate", MB_ICONERROR);
    return result;
}
