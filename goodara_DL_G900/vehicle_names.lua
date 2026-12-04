function AddTextEntry(key, value)
	Citizen.InvokeNative(GetHashKey('ADD_TEXT_ENTRY'), key, value)
end

-- Goodara | goodara.com  -  in-game vehicle display names
Citizen.CreateThread(function()
	AddTextEntry("DL_G900", "Brabus G900 (Mercedes G-Class)")
end)
