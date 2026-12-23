-- Sukunas Cursed Finger
local s, id = GetID()
s.counter_place_list={0x201}

-- Custom counter code for "Curse Counter", must match [counter.curse].code in jjk.toml
if not COUNTER_CURSE then COUNTER_CURSE = 0x201 end
-- Custom flag effect: cards with this registered are immune to breaking from Curse Counter overflow
if not EFFECT_CURSE_IMMUNE then EFFECT_CURSE_IMMUNE = 0x1f00201 end

-- Shared helper: checks the breaking point after ANY card adds a Curse Counter to tc.
-- Must be an identical copy in every script that calls tc:AddCounter(COUNTER_CURSE,...) (e.g. c1000000004.lua),
-- since there is no reliable "counter added" event to hook into instead.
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
  c:EnableCounterPermit(0x201)
	--Ignition Effect: destroy this card as a cost, place a Curse Counter
	local e1 = Effect.CreateEffect(c)
	e1:SetDescription(aux.Stringid(id, 0))
	e1:SetCategory(CATEGORY_COUNTER)
	e1:SetType(EFFECT_TYPE_IGNITION)
	e1:SetRange(LOCATION_MZONE)
	e1:SetCost(s.cost)
	e1:SetTarget(s.target)
	e1:SetOperation(s.operation)
	c:RegisterEffect(e1)

	--Continuous: ATK/DEF is always 500 x this card's own current Curse Counter count,
	--regardless of which card placed the counter(s). Every card that can hold Curse
	--Counters must register this same pair of effects on itself.
	local e2 = Effect.CreateEffect(c)
	e2:SetType(EFFECT_TYPE_SINGLE)
	e2:SetCode(EFFECT_UPDATE_ATTACK)
	e2:SetValue(function(e, c) return c:GetCounter(COUNTER_CURSE) * 500 end)
	c:RegisterEffect(e2)
	local e3 = e2:Clone()
	e3:SetCode(EFFECT_UPDATE_DEFENSE)
	c:RegisterEffect(e3)
end

--cost: destroy this card
function s.cost(e, tp, eg, ep, ev, re, r, rp, chk)
	if chk == 0 then return true end
	Duel.Destroy(e:GetHandler(), REASON_COST)
end

--target: choose 1 face-up "Cursed" monster you control
function s.tgfilter(c)
	return c:IsFaceup() and c:IsMonster() and c:IsSetCard(0xf00)
end

function s.target(e, tp, eg, ep, ev, re, r, rp, chk)
	if chk == 0 then return Duel.IsExistingMatchingCard(s.tgfilter, tp, LOCATION_MZONE, 0, 1, nil) end
	Duel.SetOperationInfo(0, CATEGORY_COUNTER, nil, 1, tp, 0)
end

--operation: add the counter, then run the shared breaking-point check
function s.operation(e, tp, eg, ep, ev, re, r, rp)
	Duel.Hint(HINT_SELECTMSG, tp, HINTMSG_SELECT)
	local tc = Duel.SelectMatchingCard(tp, s.tgfilter, tp, LOCATION_MZONE, 0, 1, 1, nil):GetFirst()
	if not tc then return end
	if not tc:AddCounter(COUNTER_CURSE, 1) then return end
	CurseBreakCheck(tc)
end