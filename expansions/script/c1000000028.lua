--Vengeance of the Spirits
local s,id=GetID()
Duel.LoadScript("jjk_utility.lua")
function s.initial_effect(c)
	--When the opponent searches: neither player can activate Spell Cards until the End Phase
	local e1=Effect.CreateEffect(c)
	e1:SetType(EFFECT_TYPE_ACTIVATE)
	e1:SetCode(EVENT_CHAINING)
	e1:SetCondition(s.condition)
	e1:SetCost(Cost.Reveal(JJK.IsCursedMonster))
	e1:SetOperation(s.activate)
	c:RegisterEffect(e1)
end
s.listed_series={SET_CURSED}
function s.condition(e,tp,eg,ep,ev,re,r,rp)
	if rp~=1-tp then return false end
	if re:IsHasCategory(CATEGORY_SEARCH) then return true end
	for _,info in ipairs({Duel.GetOperationInfo,Duel.GetPossibleOperationInfo}) do
		local ex,g,gc,dp,loc=info(ev,CATEGORY_TOHAND)
		if ex and ((loc or 0)&LOCATION_DECK>0 or (g and g:IsExists(Card.IsLocation,1,nil,LOCATION_DECK))) then return true end
	end
	return false
end
function s.activate(e,tp,eg,ep,ev,re,r,rp)
	local e1=Effect.CreateEffect(e:GetHandler())
	e1:SetType(EFFECT_TYPE_FIELD)
	e1:SetProperty(EFFECT_FLAG_PLAYER_TARGET)
	e1:SetCode(EFFECT_CANNOT_ACTIVATE)
	e1:SetTargetRange(1,1)
	e1:SetValue(function(e,re) return re:IsHasType(EFFECT_TYPE_ACTIVATE) and re:IsSpellEffect() end)
	e1:SetReset(RESET_PHASE|PHASE_END)
	Duel.RegisterEffect(e1,tp)
end
