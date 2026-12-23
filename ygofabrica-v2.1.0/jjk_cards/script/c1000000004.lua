-- Cursed Burial
local s, id = GetID()

-- Custom counter code for "Curse Counter", must match [counter.curse].code in jjk.toml and c1000000001.lua/c1000000002.lua
if not COUNTER_CURSE then COUNTER_CURSE = 0x201 end
-- Custom flag effect: cards with this registered are immune to breaking from Curse Counter overflow, must match c1000000001.lua
if not EFFECT_CURSE_IMMUNE then EFFECT_CURSE_IMMUNE = 0x1f00201 end

-- Shared helper: checks the breaking point after ANY card adds a Curse Counter to tc.
-- Must be an identical copy in every script that calls tc:AddCounter(COUNTER_CURSE,...), see c1000000001.lua.
if not CurseBreakCheck then
	function CurseBreakCheck(tc)
		if tc:IsHasEffect(EFFECT_CURSE_IMMUNE) then return end
		local ct = tc:GetCounter(COUNTER_CURSE)
		if ct * 500 > tc:GetBaseAttack() or ct * 500 > tc:GetBaseDefense() then
			Duel.Destroy(tc, REASON_EFFECT)
		end
	end
end

function s.initial_effect(c)
	--Activate: mill 1 Cursed monster, then optionally place a Curse Counter
	local e1 = Effect.CreateEffect(c)
	e1:SetDescription(aux.Stringid(id, 0))
	e1:SetType(EFFECT_TYPE_ACTIVATE)
	e1:SetCode(EVENT_FREE_CHAIN)
	e1:SetCountLimit(1, id * 10 + 1)
	e1:SetTarget(s.target1)
	e1:SetOperation(s.operation1)
	c:RegisterEffect(e1)

	--GY effect: banish this card as cost, remove Curse Counters to Special Summon from GY
	local e2 = Effect.CreateEffect(c)
	e2:SetDescription(aux.Stringid(id, 1))
	e2:SetCategory(CATEGORY_SPECIAL_SUMMON)
	e2:SetType(EFFECT_TYPE_IGNITION)
	e2:SetRange(LOCATION_GRAVE)
	e2:SetCountLimit(1, id * 10 + 2)
	e2:SetCost(s.cost2)
	e2:SetTarget(s.target2)
	e2:SetOperation(s.operation2)
	c:RegisterEffect(e2)
end

--effect 1: mill
function s.millfilter(c)
	return c:IsSetCard(0xf00) and c:IsMonster() and c:IsAbleToGrave()
end

function s.target1(e, tp, eg, ep, ev, re, r, rp, chk)
	if chk == 0 then return Duel.IsExistingMatchingCard(s.millfilter, tp, LOCATION_DECK, 0, 1, nil) end
	Duel.SetOperationInfo(0, CATEGORY_TOGRAVE, nil, 1, tp, LOCATION_DECK)
end

--filter for the optional Curse Counter placement after milling
function s.ctgfilter(c)
	return c:IsFaceup() and c:IsMonster() and c:IsSetCard(0xf00) and c:IsCanAddCounter(COUNTER_CURSE, 1)
end

function s.operation1(e, tp, eg, ep, ev, re, r, rp)
	Duel.Hint(HINT_SELECTMSG, tp, HINTMSG_TOGRAVE)
	local g = Duel.SelectMatchingCard(tp, s.millfilter, tp, LOCATION_DECK, 0, 1, 1, nil)
	if #g == 0 then return end
	Duel.SendtoGrave(g, REASON_EFFECT)

	--"if you do": optionally place a Curse Counter on a Cursed monster you control
	if not Duel.IsExistingMatchingCard(s.ctgfilter, tp, LOCATION_MZONE, 0, 1, nil) then return end
	if not Duel.SelectYesNo(tp, aux.Stringid(id, 2)) then return end
	Duel.Hint(HINT_SELECTMSG, tp, HINTMSG_SELECT)
	local tc = Duel.SelectMatchingCard(tp, s.ctgfilter, tp, LOCATION_MZONE, 0, 1, 1, nil):GetFirst()
	if tc then
		tc:AddCounter(COUNTER_CURSE, 1)
		CurseBreakCheck(tc)
	end
end

--effect 2: banish this card from GY, remove Curse Counters, revive from GY
function s.cost2(e, tp, eg, ep, ev, re, r, rp, chk)
	if chk == 0 then return true end
	Duel.Remove(e:GetHandler(), POS_FACEUP, REASON_COST)
end

function s.ctfilter(c)
	return c:IsFaceup() and c:IsMonster() and c:IsSetCard(0xf00) and c:GetCounter(COUNTER_CURSE) > 0
end

--additional gating condition: effect 2 also requires a matching Cursed monster in the Deck
function s.deckfilter(c)
	return c:IsSetCard(0xf00) and c:IsMonster()
end

function s.target2(e, tp, eg, ep, ev, re, r, rp, chk)
	if chk == 0 then
		return Duel.IsExistingMatchingCard(s.ctfilter, tp, LOCATION_MZONE, 0, 1, nil)
			and Duel.IsExistingMatchingCard(s.deckfilter, tp, LOCATION_DECK, 0, 1, nil)
	end
	Duel.SetOperationInfo(0, CATEGORY_SPECIAL_SUMMON, nil, 1, tp, LOCATION_GRAVE)
end

function s.operation2(e, tp, eg, ep, ev, re, r, rp)
	Duel.Hint(HINT_SELECTMSG, tp, HINTMSG_SELECT)
	local tc = Duel.SelectMatchingCard(tp, s.ctfilter, tp, LOCATION_MZONE, 0, 1, 1, nil):GetFirst()
	if not tc then return end
	local removed = tc:GetCounter(COUNTER_CURSE)
	tc:RemoveCounter(tp, COUNTER_CURSE, removed, REASON_EFFECT)

	local spfilter = function(c)
		return c:IsSetCard(0xf00) and c:IsMonster() and c:GetBaseAttack() <= removed * 500 and c:GetBaseDefense() <= removed * 500
			and c:IsCanBeSpecialSummoned(e, 0, tp, true, false)
	end
	if not Duel.IsExistingMatchingCard(spfilter, tp, LOCATION_GRAVE, 0, 1, nil) then return end
	Duel.Hint(HINT_SELECTMSG, tp, HINTMSG_SPSUMMON)
	local sg = Duel.SelectMatchingCard(tp, spfilter, tp, LOCATION_GRAVE, 0, 1, 1, nil)
	Duel.SpecialSummon(sg, 0, tp, tp, false, false, POS_FACEUP)
end