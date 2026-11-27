ScriptName RaceMenuErinMisc Extends RaceMenuBase

;Callbacks
String Property CALLBACK_EARS_REVERSE = "ChangeEarsReverse" AutoReadOnly
String Property CALLBACK_TAIL_REVERSE = "ChangeTailReverse" AutoReadOnly
String Property CALLBACK_VISIBLE_HEADPART = "ChangeVisibleHeadpart" AutoReadOnly
String Property CALLBACK_EAR_HAIR = "ChangeCatEarHairSync" AutoReadOnly
String Property CALLBACK_EAR_RED = "ChangeCatEarRed" AutoReadOnly
String Property CALLBACK_EAR_GREEN = "ChangeCatEarGreen" AutoReadOnly
String Property CALLBACK_EAR_BLUE = "ChangeCatEarBlue" AutoReadOnly
String Property CALLBACK_TAIL_HAIR = "ChangeCatTailHairSync" AutoReadOnly
String Property CALLBACK_TAIL_RED = "ChangeCatTailRed" AutoReadOnly
String Property CALLBACK_TAIL_GREEN = "ChangeCatTailGreen" AutoReadOnly
String Property CALLBACK_TAIL_BLUE = "ChangeCatTailBlue" AutoReadOnly

String Property CATEGORY_KEY = "rsm_erin_misc" AutoReadOnly
String Property ERIN_MISC_KEY = "ErinRace.esm" AutoReadOnly

float Property EarsReverse = 0.0 Auto Hidden
float Property TailReverse = 0.0 Auto Hidden
float Property VisibleHeadpart = 1.0 Auto Hidden
float Property CatEarHairSync = 1.0 Auto Hidden
float Property CatEarRed = 255.0 Auto Hidden
float Property CatEarGreen = 255.0 Auto Hidden
float Property CatEarBlue = 255.0 Auto Hidden
float Property CatTailHairSync = 1.0 Auto Hidden
float Property CatTailRed = 255.0 Auto Hidden
float Property CatTailGreen = 255.0 Auto Hidden
float Property CatTailBlue = 255.0 Auto Hidden
int Property CurrentHairColor = 16777215 Auto Hidden

import ErinRace

Event OnInit()
	Parent.OnInit()
	OnGameReload()
	Initial()
EndEvent

Function Initial()
	RegisterMiscEvent()
EndFunction

Function RegisterMiscEvent()
	RegisterForModEvent("ErinPresetLoadEvent_Misc", "OnErinPresetLoadEvent")
	RegisterForModEvent("RSM_HairColorChange", "OnErinHairColorChange")
	ErinRace.PrintConsole("Registered OnErinPresetLoadEvent")
EndFunction

Event OnErinHairColorChange(string eventName, string strArg, float numArg, Form formArg)
	CurrentHairColor = strArg as int
	ApplyCatColors(_targetActor)
EndEvent

Event OnErinPresetLoadEvent(string eventName, string strArg, float numArg, Form formArg)
	UpdateMiscSliders()
EndEvent

Function UpdateMiscSliders()
	ErinRace.PrintConsole("Update Misc Sliders...")
	
	EarsReverse = GetMiscData(0) as float
	SetSliderParameters(CALLBACK_EARS_REVERSE, 0.0, 1.0, 1.0, EarsReverse)
	TailReverse = GetMiscData(1) as float
	SetSliderParameters(CALLBACK_TAIL_REVERSE, 0.0, 1.0, 1.0, TailReverse)
	VisibleHeadpart = GetMiscData(2) as float
	SetSliderParameters(CALLBACK_VISIBLE_HEADPART, 0.0, 1.0, 1.0, VisibleHeadpart)
EndFunction

Event OnCategoryRequest()
	Initial()
	;AddCategory(CATEGORY_KEY, "$Erin_Misc", -770)
EndEvent

;Add custom sliders here
Event OnSliderRequest(Actor target, ActorBase targetBase, Race actorRace, Bool isFemale)
	if !IsErin(target)
		return
	endif
	EarsReverse = GetMiscData(0) as float
	AddSlider("$ERIN_RSM_EARS_REVERSE", CATEGORY_HAIR, CALLBACK_EARS_REVERSE, 0.0, 1.0, 1.0, EarsReverse)
	TailReverse = GetMiscData(1) as float
	AddSlider("$ERIN_RSM_TAIL_REVERSE", CATEGORY_HAIR, CALLBACK_TAIL_REVERSE, 0.0, 1.0, 1.0, TailReverse)
	VisibleHeadpart = GetMiscData(2) as float
	AddSlider("$ERIN_RSM_VISIBLE_HEADPART", CATEGORY_EXTRA, CALLBACK_VISIBLE_HEADPART, 0.0, 1.0, 1.0, VisibleHeadpart)
	ColorForm hair = Game.GetFormFromFile(0x00000801, "RaceMenu.esp") as ColorForm
	if hair != None
		CurrentHairColor = hair.GetColor()
	endif
	AddSlider("$ERIN_RSM_EAR_HAIR", CATEGORY_HAIR, CALLBACK_EAR_HAIR, 0.0, 1.0, 1.0, CatEarHairSync)
	AddSlider("$ERIN_RSM_EAR_RED", CATEGORY_HAIR, CALLBACK_EAR_RED, 0.0, 255.0, 1.0, CatEarRed)
	AddSlider("$ERIN_RSM_EAR_GREEN", CATEGORY_HAIR, CALLBACK_EAR_GREEN, 0.0, 255.0, 1.0, CatEarGreen)
	AddSlider("$ERIN_RSM_EAR_BLUE", CATEGORY_HAIR, CALLBACK_EAR_BLUE, 0.0, 255.0, 1.0, CatEarBlue)
	AddSlider("$ERIN_RSM_TAIL_HAIR", CATEGORY_HAIR, CALLBACK_TAIL_HAIR, 0.0, 1.0, 1.0, CatTailHairSync)
	AddSlider("$ERIN_RSM_TAIL_RED", CATEGORY_HAIR, CALLBACK_TAIL_RED, 0.0, 255.0, 1.0, CatTailRed)
	AddSlider("$ERIN_RSM_TAIL_GREEN", CATEGORY_HAIR, CALLBACK_TAIL_GREEN, 0.0, 255.0, 1.0, CatTailGreen)
	AddSlider("$ERIN_RSM_TAIL_BLUE", CATEGORY_HAIR, CALLBACK_TAIL_BLUE, 0.0, 255.0, 1.0, CatTailBlue)
	ApplyCatColors(target)
EndEvent

Event OnSliderChanged(String callback, Float value)
	if callback == CALLBACK_EARS_REVERSE
		EarsReverse = value
		ToggleReverseAnimation(_targetActor, false, EarsReverse as bool)
	elseif callback == CALLBACK_TAIL_REVERSE
		TailReverse = value
		ToggleReverseAnimation(_targetActor, true, TailReverse as bool)
	elseif callback == CALLBACK_VISIBLE_HEADPART
		VisibleHeadpart = value
		ToggleCameraDetect(_targetActor, 0, VisibleHeadpart as bool)
	elseif callback == CALLBACK_EAR_HAIR
		CatEarHairSync = value
		ApplyCatColors(_targetActor)
	elseif callback == CALLBACK_EAR_RED
		CatEarRed = value
		CatEarHairSync = 0.0
		SetSliderParameters(CALLBACK_EAR_HAIR, 0.0, 1.0, 1.0, CatEarHairSync)
		ApplyCatColors(_targetActor)
	elseif callback == CALLBACK_EAR_GREEN
		CatEarGreen = value
		CatEarHairSync = 0.0
		SetSliderParameters(CALLBACK_EAR_HAIR, 0.0, 1.0, 1.0, CatEarHairSync)
		ApplyCatColors(_targetActor)
	elseif callback == CALLBACK_EAR_BLUE
		CatEarBlue = value
		CatEarHairSync = 0.0
		SetSliderParameters(CALLBACK_EAR_HAIR, 0.0, 1.0, 1.0, CatEarHairSync)
		ApplyCatColors(_targetActor)
	elseif callback == CALLBACK_TAIL_HAIR
		CatTailHairSync = value
		ApplyCatColors(_targetActor)
	elseif callback == CALLBACK_TAIL_RED
		CatTailRed = value
		CatTailHairSync = 0.0
		SetSliderParameters(CALLBACK_TAIL_HAIR, 0.0, 1.0, 1.0, CatTailHairSync)
		ApplyCatColors(_targetActor)
	elseif callback == CALLBACK_TAIL_GREEN
		CatTailGreen = value
		CatTailHairSync = 0.0
		SetSliderParameters(CALLBACK_TAIL_HAIR, 0.0, 1.0, 1.0, CatTailHairSync)
		ApplyCatColors(_targetActor)
	elseif callback == CALLBACK_TAIL_BLUE
		CatTailBlue = value
		CatTailHairSync = 0.0
		SetSliderParameters(CALLBACK_TAIL_HAIR, 0.0, 1.0, 1.0, CatTailHairSync)
		ApplyCatColors(_targetActor)
	endif
EndEvent

Function ApplyCatColors(Actor target)
	if target == None || !IsErin(target)
		return
	endif
	bool isFemale = target.GetActorBase().GetSex() as bool
	int earColor = CurrentHairColor
	if CatEarHairSync == 0.0
		earColor = (CatEarRed as int) * 65536 + (CatEarGreen as int) * 256 + (CatEarBlue as int)
	endif
	int tailColor = CurrentHairColor
	if CatTailHairSync == 0.0
		tailColor = (CatTailRed as int) * 65536 + (CatTailGreen as int) * 256 + (CatTailBlue as int)
	endif
	NiOverride.AddNodeOverrideInt(target, isFemale, "mimi", 7, -1, earColor, true)
	NiOverride.AddNodeOverrideInt(target, isFemale, "mimiGe", 7, -1, earColor, true)
	NiOverride.AddNodeOverrideInt(target, isFemale, "Cat Tail", 7, -1, tailColor, true)
EndFunction

Event OnWarpaintRequest()
	AddWarpaint("$Erin Face Paint 01", "Actors\\Erin\\facepaint\\facepaint1.dds")
	AddWarpaint("$Erin Face Paint 02", "Actors\\Erin\\facepaint\\facepaint2.dds")
	AddWarpaint("$Erin Face Paint 03", "Actors\\Erin\\facepaint\\facepaint3.dds")
	AddWarpaint("$Erin Face Paint 04", "Actors\\Erin\\facepaint\\facepaint4.dds")
	AddWarpaint("$Erin Face Paint 05", "Actors\\Erin\\facepaint\\facepaint5.dds")
	AddWarpaint("$Erin Face Paint 06", "Actors\\Erin\\facepaint\\facepaint6.dds")
	AddWarpaint("$Erin Face Paint 07", "Actors\\Erin\\facepaint\\facepaint7.dds")
	AddWarpaint("$Erin Face Paint 08", "Actors\\Erin\\facepaint\\facepaint8.dds")
	AddWarpaint("$Erin Face Paint 09", "Actors\\Erin\\facepaint\\facepaint9.dds")
EndEvent
