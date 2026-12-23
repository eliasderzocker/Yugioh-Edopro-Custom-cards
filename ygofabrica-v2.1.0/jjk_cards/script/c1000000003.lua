-- Cursed Binding Vow
local s, id = GetID()
function s.initial_effect(c)
	-- Aktivierbar im selben Spielzug (falls Cursed Monster kontrolliert)
	local e0=Effect.CreateEffect(c)
	e0:SetType(EFFECT_TYPE_SINGLE)
	e0:SetCode(EFFECT_TRAP_ACT_IN_SET_TURN)
	e0:SetCondition(s.setcon)
	c:RegisterEffect(e0)

	-- p=nil: kann an jedes offene Monster auf beiden Spielfeldseiten ausgeruestet werden (auch gegnerische)
	aux.AddEquipProcedure(c,nil,s.tgfilter)

	-- Effekte annullieren
	local e2=Effect.CreateEffect(c)
	e2:SetType(EFFECT_TYPE_EQUIP)
	e2:SetCode(EFFECT_DISABLE)
	c:RegisterEffect(e2)

	local e3=Effect.CreateEffect(c)
	e3:SetType(EFFECT_TYPE_EQUIP)
	e3:SetCode(EFFECT_DISABLE_EFFECT)
	c:RegisterEffect(e3)
end

function s.cursedfilter(c)
	return c:IsFaceup() and c:IsSetCard(0xf00) and c:IsMonster()
end
function s.tgfilter(c)
	return c:IsFaceup() and c:IsMonster()
end
function s.setcon(e,tp,eg,ep,ev,re,r,rp)
	return Duel.IsExistingMatchingCard(s.cursedfilter,e:GetHandlerPlayer(),LOCATION_MZONE,0,1,nil)
end
