#include "triggerbot.hpp"
#include "../Options.hpp"
#include <chrono>
#include <thread>
#include <fstream>

namespace Cheat
{
	namespace Triggerbot
	{
		static bool g_TargetInCrosshair = false;
		static std::chrono::steady_clock::time_point g_LastTargetTime;
		static bool g_WaitingForDelay = false;
		static int g_JitteredDelay = 0;
		static std::ofstream g_DebugLog;

		bool IsTargetInCrosshair()
		{
			return g_TargetInCrosshair;
		}

		void DebugLog(const char* msg)
		{
			if (!g_DebugLog.is_open())
				g_DebugLog.open("triggerbot_debug.log", std::ios::out | std::ios::trunc);
			if (g_DebugLog.is_open())
			{
				g_DebugLog << msg << std::endl;
				g_DebugLog.flush();
			}
		}

		void SimulateMouseClick()
		{
			INPUT in[2] = {};
			in[0].type = INPUT_MOUSE; in[0].mi.dwFlags = MOUSEEVENTF_LEFTDOWN;
			in[1].type = INPUT_MOUSE; in[1].mi.dwFlags = MOUSEEVENTF_LEFTUP;
			SendInput(2, in, sizeof(INPUT));
		}

		void run()
		{
			DebugLog("Triggerbot thread started!");

			HWND targetHwnd = M_base::Overlay::GetTargetWindow();

			while (!g_Options.General.ShutDown)
			{
				std::this_thread::sleep_for(std::chrono::milliseconds(5));

				if (!g_Options.Triggerbot.enable)
				{
					g_TargetInCrosshair = false;
					g_WaitingForDelay = false;
					continue;
				}

				if (g_Options.Triggerbot.key != 0)
				{
					if (!(GetAsyncKeyState(g_Options.Triggerbot.key) & 0x8000))
					{
						g_TargetInCrosshair = false;
						g_WaitingForDelay = false;
						continue;
					}
				}

				if (GetForegroundWindow() != targetHwnd)
				{
					g_TargetInCrosshair = false;
					g_WaitingForDelay = false;
					continue;
				}

				float screenCenterX = (float)GetSystemMetrics(SM_CXSCREEN) / 2.0f;
				float screenCenterY = (float)GetSystemMetrics(SM_CYSCREEN) / 2.0f;

				auto entityList = C_Five.GetEntitiyList();

				static int logCounter = 0;
				logCounter++;
				if (logCounter % 200 == 0)
				{
					char buf[256];
					sprintf(buf, "Entity count: %d, Screen center: %.0f, %.0f", (int)entityList.size(), screenCenterX, screenCenterY);
					DebugLog(buf);
				}

				bool foundTarget = false;

				for (size_t i = 0; i < entityList.size(); i++)
				{
					const auto& entity = entityList[i];

					if (entity.StaticInfo.bIsLocalPlayer) continue;
					if (g_Options.Triggerbot.IgnoreDead && entity.Dead) continue;
					if (g_Options.Triggerbot.IgnoreFriends && entity.IsFriend) continue;
					if (entity.Distance > g_Options.Triggerbot.distance) continue;
					if (g_Options.Triggerbot.cVisible && !entity.Visible) continue;

					ImVec2 headPos = C_Five.WorldToScreen(entity.HeadVEC);
					ImVec2 footPos = C_Five.WorldToScreen(entity.LeftFootVEC);
					if (headPos.x == 0.f && headPos.y == 0.f) continue;
					if (footPos.x == 0.f && footPos.y == 0.f) continue;

					float boxTop = headPos.y;
					float boxBottom = footPos.y;
					if (boxBottom <= boxTop) continue;

					float boxWidth = (boxBottom - boxTop) * 0.4f;
					if (boxWidth < 18.0f) boxWidth = 18.0f;
					if (boxWidth > 240.0f) boxWidth = 240.0f;

					float boxLeft = headPos.x - boxWidth / 2.0f;
					float boxRight = headPos.x + boxWidth / 2.0f;

					if (screenCenterX >= boxLeft && screenCenterX <= boxRight &&
						screenCenterY >= boxTop && screenCenterY <= boxBottom)
					{
						foundTarget = true;
						break;
					}
				}

				if (foundTarget)
				{
					g_TargetInCrosshair = true;

					if (!g_WaitingForDelay)
					{
						g_LastTargetTime = std::chrono::steady_clock::now();
						g_WaitingForDelay = true;
						int base = g_Options.Triggerbot.delay;
						int span = (base * 25) / 100;
						g_JitteredDelay = base;
						if (span > 0)
							g_JitteredDelay = base - span + (rand() % (span * 2 + 1));
						if (g_JitteredDelay < 0) g_JitteredDelay = 0;
					}

					auto now = std::chrono::steady_clock::now();
					auto elapsed = std::chrono::duration_cast<std::chrono::milliseconds>(now - g_LastTargetTime).count();

					if (elapsed >= g_JitteredDelay)
					{
						if (g_Options.Triggerbot.AutoShoot)
						{
							SimulateMouseClick();
							g_WaitingForDelay = false;
							std::this_thread::sleep_for(std::chrono::milliseconds(60));
						}
					}
				}
				else
				{
					g_TargetInCrosshair = false;
					g_WaitingForDelay = false;
				}
			}

			DebugLog("Triggerbot thread ended!");
			if (g_DebugLog.is_open())
				g_DebugLog.close();
		}
	}
}