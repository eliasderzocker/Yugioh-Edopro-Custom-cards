--Suguru, Master of Curses
local s,id=GetID()
Duel.LoadScript("jjk_utility.lua")
function s.initial_effect(c)
	c:EnableReviveLimit()
	--Xyz Summon: 2+ Level 5 "Cursed" monsters
	Xyz.AddProcedure(c,aux.FilterBoolFunctionEx(Card.IsSetCard,SET_CURSED),5,2,nil,nil,Xyz.InfiniteMats)
	--Activate 1 "Cursed" Trap directly from the Deck
	local e1=Effect.CreateEffect(c)
	e1:SetDescription(aux.Stringid(id,0))
	e1:SetType(EFFECT_TYPE_QUICK_O)
	e1:SetCode(EVENT_FREE_CHAIN)
	e1:SetRange(LOCATION_MZONE)
	e1:SetHintTiming(0,TIMINGS_CHECK_MONSTER_E)
	e1:SetCountLimit(1,id)
	e1:SetCost(Cost.DetachFromSelf(1))
	e1:SetTarget(s.acttg)
	e1:SetOperation(s.actop)
	c:RegisterEffect(e1)
	--Same effect, for Traps that respond to the opponent's activation (e.g. "Cursed Punishment")
	local e2=Effect.CreateEffect(c)
	e2:SetDescription(aux.Stringid(id,1))
	e2:SetCategory(CATEGORY_NEGATE+CATEGORY_DESTROY)
	e2:SetType(EFFECT_TYPE_QUICK_O)
	e2:SetProperty(EFFECT_FLAG_DAMAGE_STEP+EFFECT_FLAG_DAMAGE_CAL)
	e2:SetCode(EVENT_CHAINING)
	e2:SetRange(LOCATION_MZONE)
	e2:SetCountLimit(1,id)
	e2:SetCost(Cost.DetachFromSelf(1))
	e2:SetTarget(s.resptg)
	e2:SetOperation(s.respop)
	c:RegisterEffect(e2)
	--If it would leave the field, you can detach 1 material instead
	local e3=Effect.CreateEffect(c)
	e3:SetType(EFFECT_TYPE_SINGLE+EFFECT_TYPE_CONTINUOUS)
	e3:SetProperty(EFFECT_FLAG_SINGLE_RANGE)
	e3:SetRange(LOCATION_MZONE)
	e3:SetCode(EFFECT_DESTROY_REPLACE)
	e3:SetTarget(s.reptg)
	c:RegisterEffect(e3)
	local e4=e3:Clone()
	e4:SetCode(EFFECT_SEND_REPLACE)
	c:RegisterEffect(e4)
end
s.listed_series={SET_CURSED}
function s.actfilter(c,tp)
	if not (JJK.IsCursed(c) and c:IsTrap()) then return false end
	local te=c:GetActivateEffect()
	return te and te:GetCode()==EVENT_FREE_CHAIN and te:IsActivatable(tp,true)
end
function s.acttg(e,tp,eg,ep,ev,re,r,rp,chk)
	if chk==0 then return Duel.IsExistingMatchingCard(s.actfilter,tp,LOCATION_DECK,0,1,nil,tp) end
end
function s.actop(e,tp,eg,ep,ev,re,r,rp)
	Duel.Hint(HINT_SELECTMSG,tp,aux.Stringid(id,2))
	local tc=Duel.SelectMatchingCard(tp,s.actfilter,tp,LOCATION_DECK,0,1,1,nil,tp):GetFirst()
	if not tc then return end
	Duel.ConfirmCards(1-tp,tc)
	--The Trap starts its own Chain right after this one, so it can be responded to normally
	local e1=Effect.CreateEffect(e:GetHandler())
	e1:SetType(EFFECT_TYPE_FIELD+EFFECT_TYPE_CONTINUOUS)
	e1:SetCode(EVENT_CHAIN_END)
	e1:SetLabelObject(tc)
	e1:SetOperation(function(e)
		local tc=e:GetLabelObject()
		e:Reset()
		if tc:IsLocation(LOCATION_DECK) then Duel.Activate(tc:GetActivateEffect()) end
	end)
	Duel.RegisterEffect(e1,tp)
end
function s.respfilter(c,tp,eg,ep,ev,re,r,rp)
	if not (JJK.IsCursed(c) and c:IsTrap() and c:IsAbleToGrave()) then return false end
	local te=c:GetActivateEffect()
	if not (te and te:GetCode()==EVENT_CHAINING and te:CheckCountLimit(tp)) then return false end
	local con,tg=te:GetCondition(),te:GetTarget()
	return (not con or con(te,tp,eg,ep,ev,re,r,rp)) and (not tg or tg(te,tp,eg,ep,ev,re,r,rp,0))
end
function s.resptg(e,tp,eg,ep,ev,re,r,rp,chk)
	if chk==0 then return Duel.GetLocationCount(tp,LOCATION_SZONE)>0
		and Duel.IsExistingMatchingCard(s.respfilter,tp,LOCATION_DECK,0,1,nil,tp,eg,ep,ev,re,r,rp) end
	Duel.SetOperationInfo(0,CATEGORY_NEGATE,eg,1,0,0)
end
function s.respop(e,tp,eg,ep,ev,re,r,rp)
	if Duel.GetLocationCount(tp,LOCATION_SZONE)<=0 then return end
	Duel.Hint(HINT_SELECTMSG,tp,aux.Stringid(id,2))
	local tc=Duel.SelectMatchingCard(tp,s.respfilter,tp,LOCATION_DECK,0,1,1,nil,tp,eg,ep,ev,re,r,rp):GetFirst()
	if not tc or not Duel.MoveToField(tc,tp,tp,LOCATION_SZONE,POS_FACEUP,true) then return end
	local te=tc:GetActivateEffect()
	te:UseCountLimit(tp,1,true)
	te:GetOperation()(te,tp,eg,ep,ev,re,r,rp)
	Duel.SendtoGrave(tc,REASON_RULE)
end
function s.reptg(e,tp,eg,ep,ev,re,r,rp,chk)
	local c=e:GetHandler()
	if chk==0 then return not c:IsReason(REASON_REPLACE|REASON_COST|REASON_MATERIAL|REASON_RULE)
		and c:IsReason(REASON_BATTLE|REASON_EFFECT) and c:CheckRemoveOverlayCard(tp,1,REASON_EFFECT) end
	if Duel.SelectEffectYesNo(tp,c,96) then
		c:RemoveOverlayCard(tp,1,1,REASON_EFFECT)
		return true
	end
	return false
end
