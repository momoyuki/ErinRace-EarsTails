Scriptname RaceMenuBase extends Quest

Int Property CATEGORY_HAIR = 256 AutoReadOnly
Int Property CATEGORY_EXTRA = 512 AutoReadOnly
Actor Property _targetActor Auto

Event OnInit()
EndEvent

Event OnGameReload()
EndEvent

Function RegisterForModEvent(String eventName, String callbackName) native
Function AddSlider(String name, Int section, String callback, Float minimum, Float maximum, Float interval, Float position) native
Function SetSliderParameters(String callback, Float minimum, Float maximum, Float interval, Float position) native
Function AddWarpaint(String name, String texturePath) native
