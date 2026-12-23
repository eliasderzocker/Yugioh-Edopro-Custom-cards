--Rika the Vengeance Curse
local s,id=GetID()
Duel.LoadScript("jjk_utility.lua")
function s.initial_effect(c)
	c:EnableReviveLimit()
	--Can only be Special Summoned by the effect of "Okkotsu, the Vengeful Spirit Master"
	local e1=Effect.CreateEffect(c)
	e1:SetType(EFFECT_TYPE_SINGLE)
	e1:SetProperty(EFFECT_FLAG_CANNOT_DISABLE+EFFECT_FLAG_UNCOPYABLE)
	e1:SetCode(EFFECT_SPSUMMON_CONDITION)
	e1:SetValue(function(e,se,sp,st) return se and se:GetHandler():IsCode(CARD_JJK_OKKOTSU) end)
	c:RegisterEffect(e1)
	--"Okkotsu, the Vengeful Spirit Master" cannot be destroyed by battle
	local e2=Effect.CreateEffect(c)
	e2:SetType(EFFECT_TYPE_FIELD)
	e2:SetCode(EFFECT_INDESTRUCTABLE_BATTLE)
	e2:SetRange(LOCATION_MZONE)
	e2:SetTargetRange(LOCATION_MZONE,LOCATION_MZONE)
	e2:SetTarget(aux.TargetBoolFunction(Card.IsCode,CARD_JJK_OKKOTSU))
	e2:SetValue(1)
	c:RegisterEffect(e2)
	--If destroyed by battle: add 1 "Cursed" card from the GY to the hand
	local e3=Effect.CreateEffect(c)
	e3:SetDescription(aux.Stringid(id,0))
	e3:SetCategory(CATEGORY_TOHAND)
	e3:SetType(EFFECT_TYPE_SINGLE+EFFECT_TYPE_TRIGGER_O)
	e3:SetProperty(EFFECT_FLAG_CARD_TARGET+EFFECT_FLAG_DELAY)
	e3:SetCode(EVENT_BATTLE_DESTROYED)
	e3:SetTarget(JJK.GraveToHandTarget(JJK.IsCursed))
	e3:SetOperation(JJK.GraveToHandOperation)
	c:RegisterEffect(e3)
end
s.listed_names={CARD_JJK_OKKOTSU}
s.listed_series={SET_CURSED}
