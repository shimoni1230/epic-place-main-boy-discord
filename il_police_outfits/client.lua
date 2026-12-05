local function applyOutfit(def)
    local ped = PlayerPedId()
    local model = GetEntityModel(ped)
    local data
    if model == `mp_m_freemode_01` then data = def.male
    elseif model == `mp_f_freemode_01` then data = def.female
    else
        TriggerEvent('chat:addMessage', { args = { 'מדים', 'צריך דמות mp_m / mp_f freemode' } })
        return
    end
    for id, v in pairs(data.comp) do
        SetPedComponentVariation(ped, id, v[1], v[2], 2)
    end
    for id, v in pairs(data.prop) do
        if v[1] == -1 then ClearPedProp(ped, id) else SetPedPropIndex(ped, id, v[1], v[2], true) end
    end
end

RegisterNetEvent('iluniform:apply', function(unit)
    local def = Config.Units[unit]
    if def then applyOutfit(def) end
end)

RegisterNetEvent('iluniform:denied', function()
    TriggerEvent('chat:addMessage', { args = { 'מדים', 'אין לך הרשאה' } })
end)

-- /uniform [station|field|yasam|magav|lahav433|yamar]
RegisterCommand('uniform', function(_, args)
    local unit = args[1]
    if not unit or not Config.Units[unit] then
        local list = {}
        for k, v in pairs(Config.Units) do list[#list+1] = k .. ' = ' .. v.label end
        TriggerEvent('chat:addMessage', { args = { 'מדים', table.concat(list, ' | ') } })
        return
    end
    TriggerServerEvent('iluniform:request', unit)
end, false)

-- /civ : back to nothing special (removes armor/hat)
RegisterCommand('civ', function()
    local ped = PlayerPedId()
    SetPedComponentVariation(ped, 9, 0, 0, 2)
    ClearPedProp(ped, 0)
    ClearPedProp(ped, 1)
end, false)

-- ===== Tuning tools (to find the right IDs) =====
-- /cloth <component> <drawable> <texture>   e.g. /cloth 11 55 0
RegisterCommand('cloth', function(_, a)
    SetPedComponentVariation(PlayerPedId(), tonumber(a[1]), tonumber(a[2]), tonumber(a[3]) or 0, 2)
end, false)
-- /prop <id> <drawable> <texture>   (drawable -1 clears)
RegisterCommand('prop', function(_, a)
    local id, d = tonumber(a[1]), tonumber(a[2])
    if d == -1 then ClearPedProp(PlayerPedId(), id) else SetPedPropIndex(PlayerPedId(), id, d, tonumber(a[3]) or 0, true) end
end, false)
-- /printoutfit : prints your current outfit in config format to F8 console
RegisterCommand('printoutfit', function()
    local ped, c, p = PlayerPedId(), {}, {}
    for _, id in ipairs({1,3,4,6,7,8,9,10,11}) do
        c[#c+1] = ('[%d]={%d,%d}'):format(id, GetPedDrawableVariation(ped, id), GetPedTextureVariation(ped, id))
    end
    for _, id in ipairs({0,1,2}) do
        p[#p+1] = ('[%d]={%d,%d}'):format(id, GetPedPropIndex(ped, id), GetPedPropTextureIndex(ped, id))
    end
    print('comp = { ' .. table.concat(c, ', ') .. ' },')
    print('prop = { ' .. table.concat(p, ', ') .. ' },')
end, false)
