fx_version 'cerulean'
game 'gta5'

-- ============================================================
--   GOODARA  |  Premium FiveM Vehicles & Scripts
--   https://goodara.com   *   Instant Delivery
--   1000+ Products  *  24/7 Support  *  4.95/5 Rated
-- ============================================================

name 'goodara_DL_G900'
author 'Goodara | goodara.com'
description 'Brabus G900 (Mercedes G-Class)  |  Premium FiveM Vehicle by Goodara (goodara.com)'
version '1.0.0'
repository 'https://goodara.com'

client_script 'vehicle_names.lua'

files {
    'data/vehicles.meta',
    'data/carvariations.meta',
    'data/carcols.meta',
    'data/handling.meta',
    'audioconfig/brabus850_game.dat151.rel',
    'audioconfig/brabus850_sounds.dat54.rel',
    'sfx/dlc_brabus850/*.awc'
}

data_file 'VEHICLE_METADATA_FILE' 'data/vehicles.meta'
data_file 'VEHICLE_VARIATION_FILE' 'data/carvariations.meta'
data_file 'CARCOLS_FILE' 'data/carcols.meta'
data_file 'HANDLING_FILE' 'data/handling.meta'

data_file 'AUDIO_GAMEDATA' 'audioconfig/brabus850_game.dat'
data_file 'AUDIO_SOUNDDATA' 'audioconfig/brabus850_sounds.dat'
data_file 'AUDIO_WAVEPACK' 'sfx/dlc_brabus850'
