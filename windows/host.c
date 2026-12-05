#define UNICODE
#include <windows.h>
#include <wchar.h>
#include <stdio.h>

int wmain(void) {
    wchar_t base[32768], python[32768], command[32768], media[32768];
    DWORD n = GetModuleFileNameW(NULL, base, _countof(base));
    if (!n || n >= _countof(base)) return 1;
    wchar_t *slash = wcsrchr(base, L'\\');
    if (!slash) return 1;
    *slash = 0;
    if (swprintf_s(python, _countof(python), L"%ls\\runtime\\python\\python.exe", base) < 0 ||
        swprintf_s(media, _countof(media), L"%ls\\runtime\\media", base) < 0 ||
        swprintf_s(command, _countof(command), L"\"%ls\" -B \"%ls\\BRAIN-Download\\host.py\"", python, base) < 0) return 2;
    STARTUPINFOW si = {sizeof(si)};
    PROCESS_INFORMATION pi = {0};
    si.dwFlags = STARTF_USESTDHANDLES;
    si.hStdInput = GetStdHandle(STD_INPUT_HANDLE);
    si.hStdOutput = GetStdHandle(STD_OUTPUT_HANDLE);
    si.hStdError = GetStdHandle(STD_ERROR_HANDLE);
    if (!CreateProcessW(python, command, NULL, NULL, TRUE, CREATE_NO_WINDOW, NULL, media, &si, &pi)) return 3;
    CloseHandle(pi.hThread);
    WaitForSingleObject(pi.hProcess, INFINITE);
    DWORD code = 1;
    GetExitCodeProcess(pi.hProcess, &code);
    CloseHandle(pi.hProcess);
    return (int)code;
}
