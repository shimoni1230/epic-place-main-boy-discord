local ESX, QBCore
if Config.Framework == 'esx' then ESX = exports['es_extended']:getSharedObject() end
if Config.Framework == 'qb' then QBCore = exports['qb-core']:GetCoreObject() end

local function allowed(src)
    if Config.Access == 'everyone' then return true end
    if Config.Access == 'ace' then return IsPlayerAceAllowed(src, 'iluniform.use') end
    if Config.Access == 'framework' then
        local job
        if ESX then
            local x = ESX.GetPlayerFromId(src); job = x and x.job and x.job.name
        elseif QBCore then
            local x = QBCore.Functions.GetPlayer(src); job = x and x.PlayerData.job.name
        end
        for _, j in ipairs(Config.Jobs) do if j == job then return true end end
    end
    return false
end

RegisterNetEvent('iluniform:request', function(unit)
    local src = source
    if not Config.Units[unit] then return end
    if allowed(src) then
        TriggerClientEvent('iluniform:apply', src, unit)
    else
        TriggerClientEvent('iluniform:denied', src)
    end
end)
