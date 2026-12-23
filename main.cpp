// Dear ImGui: standalone example application for DirectX 11
// Modified to launch overlay cheat system with new menu + AUTH SYSTEM

#define IMGUI_DEFINE_MATH_OPERATORS
#include "cheat/Main/Cheat.hpp"
#include <thread>
#include <chrono>
#include <string>

// Windows headers for WinMain
#include <Windows.h>

// Main code - launches cheat overlay system with authentication
int WINAPI WinMain(HINSTANCE hInstance, HINSTANCE hPrevInstance, LPSTR lpCmdLine, int nCmdShow)
{
    // ---------------------------------------------------------------------
    // 1) TEK ORNEK KORUMASI
    // Once birden fazla kopya ayni anda acilabiliyordu (bir oturumda 4 tane
    //    gozulmusu). Her biri kendi overlay'ini ciziyor, oyun bellegini
    //    4 kez okuyor ve FPS'i paylasiyordu. Tek bir mutex ile engelliyoruz.
    // ---------------------------------------------------------------------
    HANDLE hSingle = CreateMutexA(nullptr, TRUE, "Global\\premium_menu_single_instance");
    const bool alreadyRunning = (GetLastError() == ERROR_ALREADY_EXISTS);
    if (alreadyRunning)
    {
        MessageBoxA(nullptr,
            "premium_menu zaten calisiyor.\n\nBirden fazla kopya acmak FPS'i "
            "boler ve bellek okumasini katlar.",
            "premium_menu", MB_OK | MB_ICONINFORMATION);
        return 0;
    }

    // ---------------------------------------------------------------------
    // 2) CALISMA DIZINI = EXE KLASORU
    // Log dosyalari relative path ile aciliyor ("cheat_debug.log").
    // Explorer'dan acarken CWD zaten bin\ oluyor, ama baska bir yerden
    // (gorev cubugu, konsol, script) acildiginda loglar rastgele bir
    // klasore duserdi ve bulunamiyordu. Artik her zaman exe'nin yaninda.
    // ---------------------------------------------------------------------
    {
        char exePath[MAX_PATH] = {};
        if (GetModuleFileNameA(nullptr, exePath, MAX_PATH) > 0)
        {
            std::string dir(exePath);
            const size_t slash = dir.find_last_of("\\/");
            if (slash != std::string::npos)
                dir.resize(slash);
            if (!dir.empty())
                SetCurrentDirectoryA(dir.c_str());
        }
    }

    // Hide console window if it exists
    HWND consoleWindow = GetConsoleWindow();
    if (consoleWindow != NULL)
    {
        ShowWindow(consoleWindow, SW_HIDE);
    }

    // ---------------------------------------------------------------------
    // 3) LOG DOSYALARINI SILME
    // Once burada DeleteFileA ile tum loglar siliniyordu. Bu, bir sorun
    //    ciktiginda elimde uzeltmek imkansiz hale ediyordu.
    //    Artik dosyalar exe'nin yaninda kalir. Elle silmek isteyeni
    //    menu'den / klasorden yapabilir.
    // ---------------------------------------------------------------------
    Cheat::CloseLog();

    // ---------------------------------------------------------------------
    // 4) CHEAT SISTEMINI ARKA PLAN IS PARCAZIGINDA BASLAT
    // C_Start kendi render dongusune girer ve kapanis istegine kadar
    // bloklar. Ana is parcacigi ShutDown bayragini bekler.
    // ---------------------------------------------------------------------
    std::thread cheatThread([&]() {
        Cheat::C_Start();
    });
    cheatThread.detach();

    while (!g_Options.General.ShutDown)
        std::this_thread::sleep_for(std::chrono::milliseconds(100));

    if (hSingle)
    {
        ReleaseMutex(hSingle);
        CloseHandle(hSingle);
    }

    return 0;
}
