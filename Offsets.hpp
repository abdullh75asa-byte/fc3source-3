#pragma once

#include <cstdint>

namespace Cheat
{
	extern uint64_t EntityType;
	extern uint64_t Armor;
	extern uint64_t BoneManager;
	extern uint64_t PlayerInfo;
	extern uint64_t PlayerNetID;
	extern uint64_t WeaponManager;
	extern uint64_t FragInsNmGTA;
	extern uint64_t ConfigFlags;
	extern uint64_t MaxHealth;
	extern uint64_t LastVehicle;
	extern uint64_t Driver;
	extern uint64_t DoorLock;
	extern uint64_t Handling;
	extern uint64_t EngineHealth;
	extern uint64_t VehFix2;
	extern uint64_t VehFix3;
	extern uint64_t VehFix4;
	extern uint64_t VehicleState;
	extern uint64_t Stamina;
	extern uint64_t VisibleFlag;
	extern uint64_t PlayerSpeed;
	extern uint64_t SyncTree;
	extern uint64_t gravity;
	extern uint64_t invisible;
	extern uint64_t Freecam_offset;

	extern uint64_t VehDynComp;
	extern uint64_t DynCompCollider;
	extern uint64_t ColliderVelocity;
	extern uint64_t VehTransformFwd;

	// Yapi zinciri - build'e gore degisir, JSON'dan da yazilabilir.
	extern uint64_t PedInterface;   // replay + X       -> CPedInterface
	extern uint64_t PedList;        // pedinterface + X -> CPedList
	extern uint64_t ActiveCam;      // camdirector + X  -> FollowPedCamera
	extern uint64_t Health;         // ped/vehicle + X  -> can (float)
	extern uint64_t ViewMatrix;     // viewport + X     -> 4x4 matris
}