### File: `taxonomy.md`

# LabRoyale Card Taxonomy & Data Structure

Dokumen ini mendefinisikan standar untuk memperkaya data kartu (`labroyale_meta`) di dalam `cards.json`.
Tujuannya adalah memisahkan **Fakta Fisik (Attributes)** dari **Kekuatan Strategis (Roles)** untuk menghindari redundansi dan meningkatkan fleksibilitas logika AI.

---

## 1. Structure Overview

Setiap kartu memiliki objek `labroyale_meta` dengan dua sub-objek utama:

```json
"labroyale_meta": {
  "attributes": { ... }, // Fakta kualitatif (String/Boolean/List)
  "roles": { ... }       // Skor kuantitatif (Integer 0-100)
}
```

---

## 2. Attributes (Fakta Fisik)

Atribut mendefinisikan karakteristik statis kartu. Digunakan untuk filtering logika (IF/ELSE).

### `card_type`

Klasifikasi kartu berdasarkan cara kerjanya di arena.

- `"troop"`: Unit standar (Knight, Musketeer).
- `"troop_swarm"`: Unit yang terdiri dari banyak pasukan kecil (Skeleton Army, Minion Horde).
- `"building_defensive"`: Bangunan pasif untuk pertahanan (Cannon, Tesla, Inferno Tower).
- `"building_spawner"`: Bangunan yang mengeluarkan unit (Tombstone, Furnace, Huts).
- `"building_siege"`: Bangunan yang menarget tower musuh (X-Bow, Mortar).
- `"spell_damage"`: Mantra pemberi kerusakan instan (Fireball, Arrows, Zap).
- `"spell_utility"`: Mantra efek status tanpa/minim damage (Freeze, Rage, Clone, Tornado).
- `"spell_deploy"`: Unit/Mantra yang bisa ditempatkan di mana saja (Miner, Goblin Barrel, Graveyard).

### `targets` (List of Strings)

Apa yang bisa diserang oleh kartu ini?

- Berisi kombinasi dari: `["ground", "air", "buildings"]`.
- _Contoh:_
  - Valkyrie: `["ground"]`
  - Musketeer: `["ground", "air"]`
  - Hog Rider: `["buildings"]`
  - Spells (biasanya): `["ground", "air", "buildings"]`

### `range`

Jangkauan serangan efektif.

- `"melee_short"`: Sangat dekat (Valkyrie, Skeletons).
- `"melee_medium"`: Jangkauan standar melee (Knight, Mini PEKKA).
- `"melee_long"`: Melee dengan jangkauan lebih (Prince, Guards).
- `"ranged"`: Menembak dari jauh (Musketeer, Wizard).
- `"siege"`: Jangkauan ekstrem melewati sungai (X-Bow, Princess, Dart Goblin).
- `"global"`: Bisa ditaruh di mana saja (Spells, Miner).
- **`"restricted"`**: Spell yang hanya bisa ditaruh di sisi arena sendiri (The Log, Royal Delivery, Barbarian Barrel).

### `speed`

Kecepatan gerak (Movement Speed).

- `"stationary"`: Bangunan.
- `"slow"`: Golem, Giant.
- `"medium"`: Knight, Musketeer.
- `"fast"`: Mini PEKKA, Hog Rider.
- `"very_fast"`: Elite Barbarians, Wall Breakers.

### `cost_class`

Pengelompokan biaya Elixir.

- `"cycle"`: 1-2 Elixir.
- `"low"`: 3-4 Elixir.
- `"medium"`: 5-6 Elixir.
- `"heavy"`: 7+ Elixir.

---

## 3. Roles (Skor Strategis)

Skor 0-100 yang menunjukkan seberapa efektif kartu dalam tugas tertentu.
**PENTING:** Jangan masukkan bias target di sini (misal: tidak ada `tank_killer_air`). Target ditentukan oleh atribut.

### `win_condition`

Seberapa andal kartu ini menghancurkan tower musuh sebagai sumber damage utama.

- _High (80-100):_ Hog Rider, Golem, Goblin Barrel.
- _Medium (40-79):_ Miner, Rocket (Secondary Win Con).

### `tank_killer`

Kemampuan membunuh unit dengan HP tinggi (High Single Target DPS).

- _High:_ Inferno Dragon, Mini PEKKA, Hunter.
- _Logic:_ Jika `tank_killer` tinggi AND `targets` contains "air" -> Air Tank Killer.

### `swarm_clear`

Kemampuan membunuh banyak unit kecil (Area Damage / Fast Attack Speed).

- _High:_ Valkyrie, Wizard, Arrows, Log.
- _Logic:_ Jika `swarm_clear` tinggi AND `targets` contains "air" -> Anti-Air Splash (Baby Dragon).

### `distraction`

Kemampuan mengalihkan perhatian musuh (Tanking / Kiting).

- _High:_ Ice Golem (HP/Kite), Skeletons (Cheap), Giant Skeleton (Death Bomb).

### `support`

Memberikan nilai tambah di belakang tank atau saat bertahan (Buffs, Spawners, Ranged DPS).

- _High:_ Musketeer, Night Witch, Mother Witch.

### `control_reset`

Kemampuan menghentikan serangan charge atau mereset target (Stun, Freeze, Reset).

- _High:_ Zap, Electro Wizard, Zappies, Freeze, Lightning, Ice Spirit, Electro Spirit.
- _Kegunaan:_ Counter Sparky, Inferno Tower/Dragon, Prince Charge.

### `control_position`

Kemampuan memindahkan posisi musuh (Knockback, Pull, Push).

- _High:_ Tornado, Fisherman, The Log, Bowler, Fireball (Knockback).
- _Kegunaan:_ Mengaktifkan King Tower, menjauhkan unit dari tower, mengumpulkan unit untuk di-splash.

### `bridge_spam`

Kemampuan memberikan tekanan instan di jembatan (Pressure).

- _High:_ Bandit, Royal Ghost, Elite Barbarians, Battle Ram.

---

## 4. Contoh Implementasi (Mapping Logic)

### Kasus 1: Inferno Dragon (Penghancur Tank Udara)

```json
"labroyale_meta": {
  "attributes": {
    "card_type": "troop",
    "targets": ["ground", "air"],
    "range": "ranged",
    "speed": "medium",
    "cost_class": "low"
  },
  "roles": {
    "tank_killer": 100,
    "swarm_clear": 10,
    "support": 70
  }
}
```

- **Interpretasi Sistem:** Kartu ini adalah `tank_killer` (100) yang bisa menyerang `air`. -> **Excellent Air Tank Defense.**

### Kasus 2: Valkyrie (Pembersih Darat)

```json
"labroyale_meta": {
  "attributes": {
    "card_type": "troop",
    "targets": ["ground"],
    "range": "melee_medium",
    "speed": "medium",
    "cost_class": "low"
  },
  "roles": {
    "tank_killer": 60,
    "swarm_clear": 100,
    "distraction": 90
  }
}
```

- **Interpretasi Sistem:** Kartu ini adalah `swarm_clear` (100) tapi targetnya `ground`. -> **Excellent Ground Splash.** Tidak bisa untuk anti-udara.

### Kasus 3: Zap (Reset & Small Spell)

```json
"labroyale_meta": {
  "attributes": {
    "card_type": "spell_damage",
    "targets": ["ground", "air", "buildings"],
    "range": "global",
    "speed": "n/a",
    "cost_class": "cycle"
  },
  "roles": {
    "swarm_clear": 80,
    "control": 90  // Karena stun/reset
  }
}
```
