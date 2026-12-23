--Cursed Binding Vow
local s,id=GetID()
Duel.LoadScript("jjk_utility.lua")
function s.initial_effect(c)
	--Equip to any face-up monster on the field
	aux.AddEquipProcedure(c)
	--Can be activated the turn it was Set if you control a "Cursed" monster
	local e1=Effect.CreateEffect(c)
	e1:SetType(EFFECT_TYPE_SINGLE)
	e1:SetProperty(EFFECT_FLAG_SET_AVAILABLE)
	e1:SetCode(EFFECT_TRAP_ACT_IN_SET_TURN)
	e1:SetCondition(function(e) return JJK.ControlsCursed(e:GetHandlerPlayer()) end)
	c:RegisterEffect(e1)
	--Negate the equipped monster's effects
	local e2=Effect.CreateEffect(c)
	e2:SetType(EFFECT_TYPE_EQUIP)
	e2:SetCode(EFFECT_DISABLE)
	c:RegisterEffect(e2)
	local e3=e2:Clone()
	e3:SetCode(EFFECT_DISABLE_EFFECT)
	c:RegisterEffect(e3)
end
s.listed_series={SET_CURSED}
