-- ============ PLAYERS ============
CREATE TABLE IF NOT EXISTS users (
    user_id BIGINT PRIMARY KEY,
    username TEXT,
    first_name TEXT,
    level INT NOT NULL DEFAULT 1,
    exp BIGINT NOT NULL DEFAULT 0,
    energy INT NOT NULL DEFAULT 20,
    max_energy INT NOT NULL DEFAULT 20,
    last_energy_ts TIMESTAMPTZ DEFAULT NOW(),
    wins INT NOT NULL DEFAULT 0,
    losses INT NOT NULL DEFAULT 0,
    rating INT NOT NULL DEFAULT 1000,
    season_points INT NOT NULL DEFAULT 0,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- ============ WALLET ============
CREATE TABLE IF NOT EXISTS wallets (
    user_id BIGINT PRIMARY KEY REFERENCES users(user_id) ON DELETE CASCADE,
    gold BIGINT NOT NULL DEFAULT 500,
    gems BIGINT NOT NULL DEFAULT 0,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CHECK (gold >= 0 AND gems >= 0)
);

CREATE TABLE IF NOT EXISTS transactions (
    id BIGSERIAL PRIMARY KEY,
    user_id BIGINT NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    currency TEXT NOT NULL,
    amount BIGINT NOT NULL,
    reason TEXT NOT NULL,
    ref_id TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_tx_user ON transactions(user_id, created_at DESC);

-- ============ CHARACTERS ============
CREATE TABLE IF NOT EXISTS characters (
    char_id INT PRIMARY KEY,
    name TEXT NOT NULL,
    rarity TEXT NOT NULL,
    image TEXT,
    description TEXT,
    base_hp INT NOT NULL,
    base_attack INT NOT NULL,
    base_shield INT NOT NULL,
    ability TEXT,
    passive TEXT,
    enabled BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE TABLE IF NOT EXISTS user_characters (
    user_id BIGINT NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    char_id INT NOT NULL REFERENCES characters(char_id),
    level INT NOT NULL DEFAULT 1,
    exp BIGINT NOT NULL DEFAULT 0,
    acquired_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    PRIMARY KEY (user_id, char_id)
);

-- ============ WEAPONS ============
CREATE TABLE IF NOT EXISTS weapons (
    weapon_id INT PRIMARY KEY,
    name TEXT NOT NULL,
    rarity TEXT NOT NULL,
    image TEXT,
    damage INT NOT NULL,
    crit INT NOT NULL DEFAULT 5,
    accuracy INT NOT NULL DEFAULT 90,
    special TEXT,
    price BIGINT NOT NULL DEFAULT 0,
    enabled BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE TABLE IF NOT EXISTS user_weapons (
    user_id BIGINT NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    weapon_id INT NOT NULL REFERENCES weapons(weapon_id),
    level INT NOT NULL DEFAULT 1,
    exp BIGINT NOT NULL DEFAULT 0,
    acquired_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    PRIMARY KEY (user_id, weapon_id)
);

-- ============ ITEMS / INVENTORY ============
CREATE TABLE IF NOT EXISTS items (
    item_id INT PRIMARY KEY,
    name TEXT NOT NULL,
    rarity TEXT NOT NULL,
    description TEXT,
    price BIGINT NOT NULL DEFAULT 0,
    enabled BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE TABLE IF NOT EXISTS inventory (
    user_id BIGINT NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    item_id INT NOT NULL REFERENCES items(item_id),
    quantity INT NOT NULL DEFAULT 0 CHECK (quantity >= 0),
    PRIMARY KEY (user_id, item_id)
);

-- ============ BATTLES (1v1) ============
CREATE TABLE IF NOT EXISTS battles (
    battle_id TEXT PRIMARY KEY,
    challenger_id BIGINT NOT NULL,
    opponent_id BIGINT NOT NULL,
    status TEXT NOT NULL DEFAULT 'pending',
    current_turn BIGINT,
    state JSONB NOT NULL DEFAULT '{}'::jsonb,
    winner_id BIGINT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_battles_status ON battles(status);

CREATE TABLE IF NOT EXISTS battle_logs (
    id BIGSERIAL PRIMARY KEY,
    battle_id TEXT NOT NULL REFERENCES battles(battle_id) ON DELETE CASCADE,
    turn_no INT NOT NULL,
    actor_id BIGINT,
    action TEXT,
    payload JSONB,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- ============ 3v3 ============
CREATE TABLE IF NOT EXISTS three_v_three_sessions (
    session_id TEXT PRIMARY KEY,
    chat_id BIGINT,
    status TEXT NOT NULL DEFAULT 'lobby',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS three_v_three_players (
    session_id TEXT NOT NULL REFERENCES three_v_three_sessions(session_id) ON DELETE CASCADE,
    user_id BIGINT NOT NULL,
    side TEXT NOT NULL DEFAULT 'A',
    selections INT[] NOT NULL DEFAULT '{}',
    locked BOOLEAN NOT NULL DEFAULT FALSE,
    PRIMARY KEY (session_id, user_id)
);

-- ============ DUNGEON ============
CREATE TABLE IF NOT EXISTS dungeon_runs (
    run_id TEXT PRIMARY KEY,
    user_id BIGINT NOT NULL,
    room_index INT NOT NULL DEFAULT 0,
    room_type TEXT,
    state JSONB NOT NULL DEFAULT '{}'::jsonb,
    status TEXT NOT NULL DEFAULT 'active',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_dungeon_user ON dungeon_runs(user_id, status);

-- ============ QUESTS / DAILY ============
CREATE TABLE IF NOT EXISTS user_quests (
    user_id BIGINT NOT NULL,
    quest_key TEXT NOT NULL,
    progress INT NOT NULL DEFAULT 0,
    target INT NOT NULL,
    claimed BOOLEAN NOT NULL DEFAULT FALSE,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    PRIMARY KEY (user_id, quest_key)
);

CREATE TABLE IF NOT EXISTS daily_claims (
    user_id BIGINT PRIMARY KEY,
    last_claim_date DATE NOT NULL,
    streak INT NOT NULL DEFAULT 1
);

-- ============ ADMIN ============
CREATE TABLE IF NOT EXISTS admin_users (
    user_id BIGINT PRIMARY KEY,
    role TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS admin_logs (
    id BIGSERIAL PRIMARY KEY,
    admin_id BIGINT NOT NULL,
    action TEXT NOT NULL,
    payload JSONB,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- ============ WEB ROOMS (Ludo / UNO) ============
CREATE TABLE IF NOT EXISTS web_rooms (
    room_code TEXT PRIMARY KEY,
    game TEXT NOT NULL,
    host_id BIGINT NOT NULL,
    status TEXT NOT NULL DEFAULT 'lobby',
    state JSONB NOT NULL DEFAULT '{}'::jsonb,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS web_room_players (
    room_code TEXT NOT NULL REFERENCES web_rooms(room_code) ON DELETE CASCADE,
    user_id BIGINT NOT NULL,
    seat INT,
    PRIMARY KEY (room_code, user_id)
);