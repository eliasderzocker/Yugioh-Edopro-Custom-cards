-- Yuji Itadori, Sukuna's Vessel
local s, id = GetID()
s.counter_place_list={0x201}
-- Custom counter code for "Curse Counter", must match [counter.curse].code in jjk.toml and c1000000001.lua
if not COUNTER_CURSE then COUNTER_CURSE = 0x201 end
-- Custom flag effect: cards with this registered are immune to breaking from Curse Counter overflow, must match c1000000001.lua
if not EFFECT_CURSE_IMMUNE then EFFECT_CURSE_IMMUNE = 0x1f00201 end
function s.initial_effect(c)
	c:EnableCounterPermit(0x201)
	--Yuji is immune to breaking from Curse Counter overflow (he must survive to transform into Sukuna)
	local e4=Effect.CreateEffect(c)
	e4:SetType(EFFECT_TYPE_SINGLE)
	e4:SetCode(EFFECT_CURSE_IMMUNE)
	c:RegisterEffect(e4)
	--Continuous: ATK/DEF is always 500 x this card's own current Curse Counter count,
	--regardless of which card placed the counter(s). Must match c1000000001.lua's pattern.
	local e5=Effect.CreateEffect(c)
	e5:SetType(EFFECT_TYPE_SINGLE)
	e5:SetCode(EFFECT_UPDATE_ATTACK)
	e5:SetValue(function(e,c) return c:GetCounter(COUNTER_CURSE)*500 end)
	c:RegisterEffect(e5)
	local e6=e5:Clone()
	e6:SetCode(EFFECT_UPDATE_DEFENSE)
	c:RegisterEffect(e6)
  --effect 1 (Send Cursed to Grave)
	local e1=Effect.CreateEffect(c)
	e1:SetDescription(aux.Stringid(id,0))
	e1:SetCategory(CATEGORY_TOGRAVE)
	e1:SetType(EFFECT_TYPE_SINGLE+EFFECT_TYPE_TRIGGER_O)
	e1:SetCode(EVENT_SUMMON_SUCCESS)
	e1:SetCountLimit(1,id*10+1)
	e1:SetTarget(s.target1)
	e1:SetOperation(s.operation1)
	c:RegisterEffect(e1)
	local e3=e1:Clone()
	e3:SetCode(EVENT_SPSUMMON_SUCCESS)
	c:RegisterEffect(e3)
  --effect 2 (Summon Finger)
	local e2=Effect.CreateEffect(c)
	e2:SetDescription(aux.Stringid(id,1))
	e2:SetCategory(CATEGORY_SPECIAL_SUMMON+CATEGORY_TOKEN)
	e2:SetType(EFFECT_TYPE_IGNITION)
  	e2:SetRange(LOCATION_MZONE)
	e2:SetCountLimit(1,id*10+2)
	e2:SetCondition(s.condition2)
	e2:SetCost(s.cost2)
	e2:SetTarget(s.target2)
	e2:SetOperation(s.operation2)
	c:RegisterEffect(e2)
end

--effect 1
function s.tgfilter(c)
	return c:IsMonster() and c:IsSetCard(0xf00) and c:IsAbleToGrave()
end

function s.target1(e,tp,eg,ep,ev,re,r,rp,chk)
	if chk==0 then return Duel.IsExistingMatchingCard(s.tgfilter,tp,LOCATION_DECK,0,1,nil) end
	Duel.SetOperationInfo(0,CATEGORY_TOGRAVE,nil,1,tp,LOCATION_DECK)
end
function s.operation1(e,tp,eg,ep,ev,re,r,rp)
	Duel.Hint(HINT_SELECTMSG,tp,HINTMSG_TOGRAVE)
	local g=Duel.SelectMatchingCard(tp,s.tgfilter,tp,LOCATION_DECK,0,1,1,nil)
	if #g>0 then
		Duel.SendtoGrave(g,REASON_EFFECT)
	end
end

--effect 2
function s.cursedfilter(c)
	return c:IsFaceup() and c:IsSetCard(0xf00) and c:IsMonster()
end

function s.condition2(e,tp,eg,ep,ev,re,r,rp)
	return Duel.IsExistingMatchingCard(s.cursedfilter,tp,LOCATION_MZONE,0,1,nil)
end

function s.cost2(e,tp,eg,ep,ev,re,r,rp,chk)
	if chk==0 then return Duel.CheckLPCost(tp,500) end
	Duel.PayLPCost(tp,500)
end

function s.target2(e,tp,eg,ep,ev,re,r,rp,chk)
	local ct=Duel.GetMatchingGroupCount(s.cursedfilter,tp,LOCATION_MZONE,0,nil)
	local ft=Duel.GetLocationCount(tp,LOCATION_MZONE)

	if chk==0 then
		return ft>0
	end

	Duel.SetOperationInfo(0,CATEGORY_SPECIAL_SUMMON,nil,ct,tp,0)
end

function s.operation2(e,tp,eg,ep,ev,re,r,rp)
	local ct=Duel.GetMatchingGroupCount(s.cursedfilter,tp,LOCATION_MZONE,0,nil)
	local ft=Duel.GetLocationCount(tp,LOCATION_MZONE)
	local max=math.min(ct,ft)

	if max<=0 then return end

	for i=1,max do
		local token=Duel.CreateToken(tp,1000000001)
		Duel.SpecialSummonStep(token,0,tp,tp,false,false,POS_FACEUP)
	end
	Duel.SpecialSummonComplete()
end