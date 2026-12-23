--Yuji Itadori, Sukuna's Vessel
local s,id=GetID()
Duel.LoadScript("jjk_utility.lua")
function s.initial_effect(c)
	--Not destroyed by having too many Curse Counters
	local e1=Effect.CreateEffect(c)
	e1:SetType(EFFECT_TYPE_SINGLE)
	e1:SetProperty(EFFECT_FLAG_SINGLE_RANGE)
	e1:SetRange(LOCATION_MZONE)
	e1:SetCode(EFFECT_CURSE_IMMUNE)
	c:RegisterEffect(e1)
	--Send 1 "Cursed" monster from the Deck to the GY
	JJK.AddSummonMill(c,id,JJK.IsCursedMonster,true)
	--Special Summon "Sukunas Cursed Finger" Tokens
	local e2=Effect.CreateEffect(c)
	e2:SetDescription(aux.Stringid(id,1))
	e2:SetCategory(CATEGORY_SPECIAL_SUMMON+CATEGORY_TOKEN)
	e2:SetType(EFFECT_TYPE_IGNITION)
	e2:SetRange(LOCATION_MZONE)
	e2:SetCountLimit(1,{id,1})
	e2:SetCost(Cost.PayLP(500))
	e2:SetTarget(s.tktg)
	e2:SetOperation(s.tkop)
	c:RegisterEffect(e2)
end
s.listed_names={CARD_JJK_FINGER}
s.listed_series={SET_CURSED}
function s.cantoken(tp)
	return Duel.GetLocationCount(tp,LOCATION_MZONE)>0
		and Duel.IsPlayerCanSpecialSummonMonster(tp,CARD_JJK_FINGER,SET_CURSED,TYPE_MONSTER|TYPE_EFFECT|TYPE_TOKEN,0,1000,2,RACE_SPELLCASTER,ATTRIBUTE_DARK)
end
function s.tktg(e,tp,eg,ep,ev,re,r,rp,chk)
	if chk==0 then return s.cantoken(tp) end
	Duel.SetOperationInfo(0,CATEGORY_TOKEN,nil,1,tp,0)
	Duel.SetOperationInfo(0,CATEGORY_SPECIAL_SUMMON,nil,1,tp,0)
end
function s.tkop(e,tp,eg,ep,ev,re,r,rp)
	if not s.cantoken(tp) then return end
	local ct=Duel.GetMatchingGroupCount(JJK.IsFaceupCursed,tp,LOCATION_MZONE,0,nil)
	ct=math.min(ct,Duel.GetLocationCount(tp,LOCATION_MZONE))
	if Duel.IsPlayerAffectedByEffect(tp,CARD_BLUEEYES_SPIRIT) then ct=math.min(ct,1) end
	for i=1,ct do
		local token=Duel.CreateToken(tp,CARD_JJK_FINGER)
		Duel.SpecialSummonStep(token,0,tp,tp,false,false,POS_FACEUP)
	end
	Duel.SpecialSummonComplete()
end
