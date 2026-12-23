--Shared helpers for the Jujutsu Kaisen ("Cursed") cards
if JJK then return end
JJK={}

SET_CURSED          = 0xf00
COUNTER_CURSE       = 0x201
--Custom flag: monsters with this effect are not destroyed by having too many Curse Counters
EFFECT_CURSE_IMMUNE = 0x1f00201

CARD_JJK_FINGER     = 1000000001
CARD_JJK_YUJI       = 1000000002
CARD_JJK_SHIKIGAMI  = 1000000007
CARD_JJK_OKKOTSU    = 1000000015
CARD_JJK_RIKA       = 1000000016

function JJK.IsCursed(c)
	return c:IsSetCard(SET_CURSED)
end
function JJK.IsCursedMonster(c)
	return c:IsSetCard(SET_CURSED) and c:IsMonster()
end
function JJK.IsFaceupCursed(c)
	return c:IsFaceup() and JJK.IsCursedMonster(c)
end
function JJK.ControlsCursed(tp)
	return Duel.IsExistingMatchingCard(JJK.IsFaceupCursed,tp,LOCATION_MZONE,0,1,nil)
end

--Curse Counters: every "Cursed" monster can hold them and gains 500 ATK/DEF for each.
--Registered once per duel for all monsters, so it also covers "Cursed Shikigami" (Normal Monsters run no script).
do
	local e1=Effect.GlobalEffect()
	e1:SetType(EFFECT_TYPE_FIELD)
	e1:SetProperty(EFFECT_FLAG_CANNOT_DISABLE)
	e1:SetCode(EFFECT_COUNTER_PERMIT+COUNTER_CURSE)
	e1:SetTargetRange(LOCATION_MZONE,LOCATION_MZONE)
	e1:SetTarget(function(e,c) return JJK.IsCursedMonster(c) end)
	e1:SetValue(LOCATION_MZONE)
	Duel.RegisterEffect(e1,0)
	local e2=Effect.GlobalEffect()
	e2:SetType(EFFECT_TYPE_FIELD)
	e2:SetProperty(EFFECT_FLAG_CANNOT_DISABLE)
	e2:SetCode(EFFECT_UPDATE_ATTACK)
	e2:SetTargetRange(LOCATION_MZONE,LOCATION_MZONE)
	e2:SetTarget(function(e,c) return c:GetCounter(COUNTER_CURSE)>0 end)
	e2:SetValue(function(e,c) return c:GetCounter(COUNTER_CURSE)*500 end)
	Duel.RegisterEffect(e2,0)
	local e3=e2:Clone()
	e3:SetCode(EFFECT_UPDATE_DEFENSE)
	Duel.RegisterEffect(e3,0)
end
function JJK.CanPlaceCurse(c)
	return JJK.IsFaceupCursed(c) and c:IsCanAddCounter(COUNTER_CURSE,1)
end
--Places 1 Curse Counter, then destroys the monster if it cannot bear the curse.
--Always use this instead of Card.AddCounter.
function JJK.PlaceCurse(tc)
	if not tc:AddCounter(COUNTER_CURSE,1) or tc:IsHasEffect(EFFECT_CURSE_IMMUNE) then return end
	local power=tc:GetCounter(COUNTER_CURSE)*500
	if power>tc:GetBaseAttack() or (tc:HasDefense() and power>tc:GetBaseDefense()) then
		Duel.Destroy(tc,REASON_EFFECT)
	end
end

--Send 1 card matching "filter" from the Deck to the GY
function JJK.MillTarget(filter)
	return function(e,tp,eg,ep,ev,re,r,rp,chk)
		if chk==0 then return Duel.IsExistingMatchingCard(aux.AND(filter,Card.IsAbleToGrave),tp,LOCATION_DECK,0,1,nil) end
		Duel.SetOperationInfo(0,CATEGORY_TOGRAVE,nil,1,tp,LOCATION_DECK)
	end
end
function JJK.MillOperation(filter)
	return function(e,tp,eg,ep,ev,re,r,rp)
		Duel.Hint(HINT_SELECTMSG,tp,HINTMSG_TOGRAVE)
		local g=Duel.SelectMatchingCard(tp,aux.AND(filter,Card.IsAbleToGrave),tp,LOCATION_DECK,0,1,1,nil)
		if #g>0 then Duel.SendtoGrave(g,REASON_EFFECT) end
	end
end
--"When this card is Normal or Special Summoned: You can send 1 [filter] from your Deck to the GY"
function JJK.AddSummonMill(c,id,filter,once_per_turn)
	local e1=Effect.CreateEffect(c)
	e1:SetDescription(aux.Stringid(id,0))
	e1:SetCategory(CATEGORY_TOGRAVE)
	e1:SetType(EFFECT_TYPE_SINGLE+EFFECT_TYPE_TRIGGER_O)
	e1:SetProperty(EFFECT_FLAG_DELAY)
	e1:SetCode(EVENT_SUMMON_SUCCESS)
	if once_per_turn then e1:SetCountLimit(1,id) end
	e1:SetTarget(JJK.MillTarget(filter))
	e1:SetOperation(JJK.MillOperation(filter))
	c:RegisterEffect(e1)
	local e2=e1:Clone()
	e2:SetCode(EVENT_SPSUMMON_SUCCESS)
	c:RegisterEffect(e2)
end

--Add 1 card matching "filter" from the Deck to the hand
function JJK.SearchTarget(filter)
	return function(e,tp,eg,ep,ev,re,r,rp,chk)
		if chk==0 then return Duel.IsExistingMatchingCard(aux.AND(filter,Card.IsAbleToHand),tp,LOCATION_DECK,0,1,nil) end
		Duel.SetOperationInfo(0,CATEGORY_TOHAND,nil,1,tp,LOCATION_DECK)
	end
end
function JJK.SearchOperation(filter)
	return function(e,tp,eg,ep,ev,re,r,rp)
		Duel.Hint(HINT_SELECTMSG,tp,HINTMSG_ATOHAND)
		local g=Duel.SelectMatchingCard(tp,aux.AND(filter,Card.IsAbleToHand),tp,LOCATION_DECK,0,1,1,nil)
		if #g>0 then
			Duel.SendtoHand(g,nil,REASON_EFFECT)
			Duel.ConfirmCards(1-tp,g)
		end
	end
end

--Target 1 card matching "filter" in your GY; add it to the hand
function JJK.GraveToHandTarget(filter)
	return function(e,tp,eg,ep,ev,re,r,rp,chk,chkc)
		local f=aux.AND(filter,Card.IsAbleToHand)
		if chkc then return chkc:IsControler(tp) and chkc:IsLocation(LOCATION_GRAVE) and f(chkc) end
		if chk==0 then return Duel.IsExistingTarget(f,tp,LOCATION_GRAVE,0,1,nil) end
		Duel.Hint(HINT_SELECTMSG,tp,HINTMSG_ATOHAND)
		local g=Duel.SelectTarget(tp,f,tp,LOCATION_GRAVE,0,1,1,nil)
		Duel.SetOperationInfo(0,CATEGORY_TOHAND,g,1,0,0)
	end
end
function JJK.GraveToHandOperation(e,tp,eg,ep,ev,re,r,rp)
	local tc=Duel.GetFirstTarget()
	if tc:IsRelateToEffect(e) then Duel.SendtoHand(tc,nil,REASON_EFFECT) end
end
