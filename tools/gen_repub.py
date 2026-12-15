# -*- coding: utf-8 -*-
"""Build the 'Republic' (共和国) faction into a copy of YR rulesmd.ini.

Every Republic object is a NEW type that inherits an existing object's
artwork through the rules `Image=` key, therefore no new .shp/.vxl/.pcx
art is required and no original faction definition is modified.
"""

import io
import os
import re

ORIG = r'D:\YURI\_extract\orig\rulesmd.ini'
BUILD = r'D:\YURI\工作区\build'
OUT = os.path.join(BUILD, 'rulesmd.ini')

REP = 'Republic'
OTHER_HOUSES = 'Americans,Alliance,French,Germans,British,Africans,Arabs,Russians,YuriCountry'
OWNER = 'Confederation'

# ---------------------------------------------------------------------------
# object tables: (new_id, donor_id, prerequisite, overrides)
# ---------------------------------------------------------------------------

BUILDINGS = [
    ('REPPOWR', 'GAPOWR', 'NACNST', {
        'Power': '200', 'TechLevel': '1',
        'InfantryAbsorb': 'yes', 'UnitAbsorb': 'no', 'Passengers': '5',
        'SizeLimit': '15', 'ExtraPower': '100', 'PipScale': 'Passengers'}),
    ('REPHAND', 'NAHAND', 'POWER,NACNST', {
        'TechLevel': '2', 'Factory': 'InfantryType'}),
    ('REPRADR', 'GAAIRC', 'NAREFN,NACNST', {
        'TechLevel': '3', 'Helipad': 'yes', 'Radar': 'yes',
        'Factory': 'AircraftType', 'UnitReload': 'yes', 'NumberOfDocks': '4',
        'SuperWeapon': 'SpyPlaneSpecial', 'SuperWeapon2': 'AmericanParaDropSpecial'}),
    ('REPWEAP', 'NAWEAP', 'NAREFN,REPHAND,NACNST', {
        'TechLevel': '2', 'WeaponsFactory': 'yes', 'Factory': 'UnitType'}),
    ('REPDEPT', 'GADEPT', 'REPWEAP,NACNST', {
        'TechLevel': '6', 'UnitRepair': 'yes'}),
    ('REPTECH', 'GATECH', 'REPWEAP,RADAR,NACNST', {
        'TechLevel': '8', 'SuperWeapon': ''}),
    ('REPYARD', 'GAYARD', 'NAREFN,POWER,NACNST', {
        'TechLevel': '4', 'Naval': 'yes', 'WaterBound': 'yes',
        'Factory': 'UnitType', 'WeaponsFactory': 'yes', 'UnitRepair': 'yes',
        'NumberOfDocks': '1'}),
    # ---- basic defences (unlocked by the barracks) ----
    ('REPILL', 'GAPILL', 'BARRACKS,NACNST', {'Primary': 'Vulcan2'}),
    ('REPBNKR', 'NABNKR', 'BARRACKS,NACNST', {}),
    ('REPGUN', 'YAGGUN', 'BARRACKS,NACNST', {}),
    ('REPTBNK', 'NATBNK', 'BARRACKS,NACNST', {}),
    # ---- radar defences (unlocked by the airforce command) ----
    ('REPRIS', 'ATESLA', 'POWER,RADAR,NACNST', {
        'Primary': 'PrismShot', 'Secondary': 'PrismSupport', 'TechLevel': '6'}),
    ('REPTESLA', 'TESLA', 'POWER,RADAR,NACNST', {
        'Primary': 'CoilBolt', 'Secondary': 'OPCoilBolt', 'TechLevel': '5'}),
    ('REPSAM', 'NASAM', 'RADAR,NACNST', {'TechLevel': '4'}),
    ('REPFLAK', 'NAFLAK', 'RADAR,NACNST', {'Primary': 'FlakWeapon', 'TechLevel': '4'}),
    # ---- unlocked by the battle lab ----
    ('REPNRCT', 'NANRCT', 'REPTECH,NACNST', {'TechLevel': '9'}),
    ('REPINDP', 'NAINDP', 'REPTECH,NAREFN,NACNST', {'TechLevel': '10'}),
    ('REPCOM', 'GAROBO', 'REPTECH,NACNST', {'PowersUnit': 'REPROBO', 'TechLevel': '9'}),
    ('REPOREP', 'GAOREP', 'REPTECH,NAREFN,NACNST', {'TechLevel': '10'}),
    ('REPSAT', 'GASPYSAT', 'REPTECH,NACNST', {'TechLevel': '9'}),
    ('REPGAP', 'GAGAP', 'REPTECH,NACNST', {'TechLevel': '7'}),
    ('REPMISL', 'NAMISL', 'REPTECH,NACNST', {'SuperWeapon': 'NukeSpecial', 'TechLevel': '10'}),
    ('REPCSPH', 'GACSPH', 'REPTECH,NACNST', {
        'SuperWeapon': 'ChronoSphereSpecial', 'TechLevel': '10'}),
    ('REPWEAT', 'GAWEAT', 'REPTECH,NACNST', {
        'SuperWeapon': 'LightningStormSpecial', 'TechLevel': '10'}),
]

INFANTRY = [
    ('REPPLA', 'GHOST', 'REPHAND', {
        'Primary': 'Para', 'Secondary': 'MissileLauncher',
        'ElitePrimary': 'ParaE', 'EliteSecondary': 'MissileLauncherE',
        'OccupyWeapon': 'UCPsychicJab', 'EliteOccupyWeapon': 'UCElitePsychicJab',
        'Occupier': 'yes', 'Cost': '100', 'Strength': '125', 'Armor': 'flak',
        # inherited from the Navy SEAL: C4 makes him blow up buildings instead
        # of shooting, and CreateSound is his global announce voice
        'C4': '', 'CreateSound': '',
        # the SEAL's SpeedType/MovementZone let him swim; the PLA is a normal
        # foot soldier, so give him the standard infantry movement values
        'SpeedType': 'Foot', 'MovementZone': 'Infantry',
        'Speed': '5', 'TechLevel': '1', 'BuildLimit': '',
        'UIName': 'Name:REPPLA'}),
    ('REPENG', 'ENGINEER', 'REPHAND', {'TechLevel': '1'}),
    ('REPSHK', 'SHK', 'REPHAND', {'TechLevel': '5'}),
    ('REPDOG', 'ADOG', 'REPHAND', {'TechLevel': '2'}),
    ('REPCLEG', 'CLEG', 'REPHAND,REPTECH', {'TechLevel': '9'}),
    ('REPCCOM', 'CCOMAND', 'REPHAND,REPTECH', {
        'RequiresStolenAlliedTech': '', 'TechLevel': '9'}),
    ('REPTANY', 'TANY', 'REPHAND,REPTECH', {'TechLevel': '9'}),
    ('REPBORIS', 'BORIS', 'REPHAND,REPTECH', {'TechLevel': '9'}),
    ('REPSPY', 'SPY', 'REPHAND,REPTECH', {'TechLevel': '5'}),
    ('REPLUNR', 'LUNR', 'REPHAND,REPTECH', {'TechLevel': '9'}),
]

VEHICLES = [
    ('REPMCV', 'AMCV', 'REPWEAP,REPDEPT', {
        'AllowedToStartInMultiplayer': 'no',
        'DeploysInto': 'NACNST', 'TechLevel': '10', 'Cost': '3000'}),
    ('REPHTNK', 'HTNK', 'REPWEAP', {'TechLevel': '2'}),
    ('REPGATT', 'YTNK', 'REPWEAP', {'TechLevel': '4'}),
    ('REPHTK', 'HTK', 'REPWEAP', {'TechLevel': '3'}),
    ('REPV3', 'V3', 'REPWEAP', {'TechLevel': '3'}),
    ('REPFV', 'FV', 'REPWEAP', {'TechLevel': '3'}),
    ('REPDRON', 'DRON', 'REPWEAP', {'TechLevel': '4'}),
    ('REPSHAD', 'SHAD', 'REPWEAP', {'TechLevel': '7'}),
    ('REPROBO', 'ROBO', 'REPWEAP,REPCOM', {'TechLevel': '2'}),
    ('REPHARV', 'HARV', 'REPWEAP,NAREFN', {
        'Primary': '120mm', 'ElitePrimary': '120mmE', 'Teleporter': 'yes',
        'Locomotor': '{4A582747-9839-11d1-B709-00A024DDAFD1}',
        'ChronoInSound': 'ChronoMinerTeleport', 'ChronoOutSound': 'ChronoMinerTeleport',
        'Storage': '40', 'TechLevel': '1', 'Cost': '1400',
        'Dock': 'NAREFN,GAREFN'}),
    ('REPDEST', 'DEST', 'REPYARD', {'TechLevel': '4'}),
    ('REPDLPH', 'DLPH', 'REPYARD,REPTECH', {'TechLevel': '5'}),
    ('REPSQD', 'SQD', 'REPYARD,REPTECH', {'TechLevel': '9'}),
    ('REPSUB', 'SUB', 'REPYARD', {
        'Primary': 'BoomerTorpedo', 'ElitePrimary': 'BoomerTorpedoE',
        'Secondary': 'CruiseLauncher', 'Spawns': 'CMISL', 'SpawnsNumber': '2',
        'LandTargeting': '2', 'NavalTargeting': '7', 'TechLevel': '2'}),
    ('REPTS', 'SAPC', 'REPYARD', {
        'Primary': '20mmRapid', 'ElitePrimary': '20mmRapidE', 'TechLevel': '2'}),
    ('REPAEGIS', 'AEGIS', 'REPYARD,RADAR', {
        'Primary': 'REPAegisLauncher', 'ElitePrimary': 'REPAegisLauncherE',
        'LandTargeting': '', 'NavalTargeting': '', 'TechLevel': '7'}),
    ('REPCARRIER', 'CARRIER', 'REPYARD,REPTECH', {
        'Spawns': 'HORNET', 'SpawnsNumber': '5', 'TechLevel': '7'}),
    ('REPDRED', 'DRED', 'REPYARD,REPTECH', {'TechLevel': '6'}),
    ('REPZEP', 'ZEP', 'REPWEAP,REPTECH', {'TechLevel': '10'}),
    ('REPAPOC', 'APOC', 'REPWEAP,REPTECH', {'TechLevel': '7'}),
    ('REPBFRT', 'BFRT', 'REPWEAP,REPTECH', {'TechLevel': '10'}),
    ('REPSCHP', 'SCHP', 'REPWEAP,REPTECH', {
        'Primary': 'REPSiegeMissile', 'ElitePrimary': 'REPSiegeMissile',
        'TechLevel': '7'}),
    ('REPMGTK', 'MGTK', 'REPWEAP,REPTECH', {'TechLevel': '9'}),
    ('REPSREF', 'SREF', 'REPWEAP,REPTECH', {'TechLevel': '8'}),
]

AIRCRAFT = [
    ('REPBEAG', 'BEAG', 'REPRADR', {
        'Dock': 'REPRADR', 'Ammo': '2', 'TechLevel': '3',
        'Primary': 'REPMaverick2', 'ElitePrimary': 'REPMaverick2E',
        'CanPassiveAquire': 'yes', 'CanRetaliate': 'yes',
        # a Fighter=yes aircraft cannot attack airborne targets in this engine
        # (no air-to-air at all), so the Republican Eagle is a hovering strike
        # aircraft: it keeps airport production/docking and defends itself.
        'Fighter': '', 'GuardRange': '30', 'PreventAttackMove': ''}),
]

ALIASES = ['POWER', 'RADAR', 'BARRACKS', 'PROC', 'TECH', 'FACTORY']

NEW_TAIL = r'''
; *****************************************************************************
; *** REPUBLIC - new weapons & projectiles                                   ***
; *****************************************************************************

; Guided missile of the Republican Aegis cruiser.  Same missile as the Allied
; Aegis, but able to engage air, ground and naval targets.
[REPAegisMissile]
Arm=1
High=yes
Shadow=no
AA=yes
AG=yes
AS=yes
Image=MEDUSA
CourseLockDuration=15
ROT=20
Scalable=yes
SubjectToCliffs=no
SubjectToElevation=no
SubjectToWalls=no

; The stock SAMWH does 0% damage against wood/steel/concrete - i.e. every
; building - which is why the Aegis could shoot units but not structures.
[REPAegisWH]
Wall=yes
CellSpread=.4
Verses=100%,100%,100%,100%,100%,100%,75%,75%,60%,100%,100%
InfDeath=3

[REPAegisLauncher]
Damage=100
ROF=15
Range=12
Projectile=REPAegisMissile
Warhead=REPAegisWH
Speed=120
Report=AegisAttack
Sound=AegisAttack

[REPAegisLauncherE]
Damage=150
ROF=12
Range=12
Projectile=REPAegisMissile
Warhead=REPAegisWH
Speed=120
Report=AegisAttack
Sound=AegisAttack

; Air weapon of the Republican siege chopper: anti-tank missile that can
; engage both ground and air targets.
[REPSiegeMissile]
Damage=60
ROF=45
Range=8
MinimumRange=1
Projectile=AAHeatSeeker2
Warhead=GUARDWH
Speed=40
Burst=1
Report=GuardianGIDeployedAttack
Sound=GuardianGIDeployedAttack

; Republican Black Eagle missile.  Same damage/ROF/range as the allied one,
; but the projectile is the AA capable heat seeker (the stock Black Eagle
; used AAHeatSeeker2 as well before the retail data switched it to a
; ground-only missile), so the plane's payload covers ground and air.
[REPMaverick2]
Damage=200
ROF=10
Range=6
Projectile=AAHeatSeeker2
Warhead=ORCAAP
Speed=70
Burst=1
Report=BlackEagleAttack
Sound=BlackEagleAttack

[REPMaverick2E]
Damage=400
ROF=10
Range=9
Projectile=AAHeatSeeker2
Warhead=ORCAAP
Speed=70
Burst=1
Report=BlackEagleAttack
Sound=BlackEagleAttack
'''


# ---------------------------------------------------------------------------
# INI helpers
# ---------------------------------------------------------------------------

def split_sections(text):
    lines = text.split('\n')
    pre, out, cur, body = [], [], None, []
    for line in lines:
        m = re.match(r'^\[([^\]]+)\]\s*(?:;.*)?$', line)
        if m:
            if cur is None:
                pre = body
            else:
                out.append((cur, body))
            cur, body = m.group(1), []
        else:
            body.append(line)
    if cur is not None:
        out.append((cur, body))
    return pre, out


def set_key(body, key, value):
    pat = re.compile(r'^(\s*)' + re.escape(key) + r'\s*=', re.I)
    for i, line in enumerate(body):
        if pat.match(line):
            body[i] = f'{key}={value}'
            return
    body.append(f'{key}={value}')


def del_key(body, key):
    pat = re.compile(r'^\s*' + re.escape(key) + r'\s*=', re.I)
    body[:] = [l for l in body if not pat.match(l)]


def get_key(body, key):
    pat = re.compile(r'^\s*' + re.escape(key) + r'\s*=\s*([^;]*)', re.I)
    for line in body:
        m = pat.match(line)
        if m:
            return m.group(1).strip()
    return None


def prepend_list(body, key, extra):
    cur = get_key(body, key)
    if cur is None:
        return set_key(body, key, extra)
    if cur.strip() == extra.strip():
        return body
    return set_key(body, key, extra + ',' + cur)


def extend_list(body, key, extra):
    cur = get_key(body, key)
    if cur is None:
        body.append(f'{key}={extra}')
        return
    items = [x.strip() for x in cur.replace('\t', ' ').split(',') if x.strip()]
    low = {x.upper() for x in items}
    for e in extra.split(','):
        e = e.strip()
        if e and e.upper() not in low:
            items.append(e)
            low.add(e.upper())
    set_key(body, key, ','.join(items))


def append_types(body, ids):
    nums = [i for i, l in enumerate(body) if re.match(r'^\s*\d+\s*=', l)]
    last = nums[-1]
    cur = int(re.match(r'^\s*(\d+)\s*=', body[last]).group(1))
    body[last + 1:last + 1] = [f'{cur + i + 1}={t}' for i, t in enumerate(ids)]


ALIAS_MAP = {
    'REPPOWR': 'POWER', 'REPHAND': 'BARRACKS', 'REPWEAP': 'FACTORY',
    'REPTECH': 'TECH', 'REPDEPT': 'NADEPT', 'REPYARD': 'NAYARD',
    'REPREFN': 'NAREFN', 'REPCNST': 'NACNST',
}


def prune_dangling(text):
    """drop references to REP* sections that were not generated.
    Inside REP* sections the dropped buildings are replaced by engine aliases
    (POWER/BARRACKS/FACTORY/TECH); elsewhere they are simply removed, because a
    [General] alias list must never contain its own alias."""
    have = set(m.group(1).upper() for m in re.finditer(r'(?m)^\[([^\]]+)\]', text))
    cur = ''
    out = []
    for line in text.split('\n'):
        m = re.match(r'^\[([^\]]+)\]', line)
        if m:
            cur = m.group(1).upper()
        if 'REP' in line and '=' in line:
            k, v = line.split('=', 1)
            toks = v.split(',')
            kept = []
            for tok in toks:
                core = tok.split(';')[0].strip()
                up = core.upper()
                if up.startswith('REP') and up not in have:
                    if cur.startswith('REP') and up in ALIAS_MAP:
                        kept.append(ALIAS_MAP[up])
                    continue
                if up in ALIAS_MAP and cur.startswith('REP'):
                    kept.append(ALIAS_MAP[up])
                    continue
                kept.append(tok)
            if len(kept) != len(toks):
                line = k + '=' + ','.join(kept)
        out.append(line)
    return '\n'.join(out)


def main():
    import os
    SAFE = os.environ.get('REPUB_SAFE') == '1'
    NOLISTS = os.environ.get('REPUB_NOLISTS') == '1'
    NOBPS = os.environ.get('REPUB_NOBPS') == '1'
    STOCKBASE = os.environ.get('REPUB_STOCKBASE') == '1'
    NOSTRIP = os.environ.get('REPUB_NOSTRIP') == '1'
    STRIPMODE = os.environ.get('REPUB_STRIPMODE', 'forbid')
    FORBID_ONLY = os.environ.get('REPUB_FORBID_ONLY', '')
    AI_LISTS = os.environ.get('REPUB_AILISTS', '0') == '1'
    FORBID_LIST = {x.strip().upper() for x in os.environ.get('REPUB_FORBID_LIST', '').split(',') if x.strip()}
    # dummy forms referenced by UnloadingClass must stay usable
    UNLOAD_FORMS = {'HORV', 'SCHD', 'CMON', 'SLAV', 'YUROB',
                    # the Republic's base is the stock soviet construction yard
                    # and MCV (the engine hands the soviet MCV out on this side),
                    # so they must stay ownable or the base cannot be rebuilt
                    'NACNST', 'SMCV', 'NAREFN', 'GAPOWR', 'GAWEAP',
                    # [General] NodRegularPower=NAPOWR: the engine resolves the
                    # side's power plant while setting up a house and null-derefs
                    # (004F671D) if the house cannot own it
                    # the nuke silo must stay usable by its owner, the engine
                    # looks it up when the MultiMissile superweapon fires
                    'NAMISL'}
    _subset = [x.strip() for x in os.environ.get('REPUB_SUBSET', '').split(',') if x.strip()]
    text = io.open(ORIG, 'r', encoding='latin1', newline='').read()
    assert '\r\n' in text
    pre, sections = split_sections(text)
    sec = {name.upper(): body for name, body in sections}

    # ------------------------------------------------------------------
    # [General] - register the new buildings in the global lists the engine
    #             uses for prerequisite aliases / base unit detection
    # ------------------------------------------------------------------
    g = sec['GENERAL']
    if not SAFE and not NOLISTS:
        # the POWER alias is what makes barracks/refinery prerequisites
        # satisfiable for the Republic's own power plant
        extend_list(g, 'PrerequisitePower', 'REPPOWR')
        # extend_list(g, 'PrerequisiteFactory', 'REPWEAP')
        # extend_list(g, 'PrerequisiteBarracks', 'REPHAND')
        # the Republic's airfield doubles as its radar (like GAAIRC)
        extend_list(g, 'PrerequisiteRadar', 'REPRADR')
        # extend_list(g, 'PrerequisiteTech', 'REPTECH')
        # stock refineries already in PrerequisiteProc
        # extend_list(g, 'Shipyard', 'REPYARD')
        # extend_list(g, 'RepairBay', 'REPDEPT')
        if not STOCKBASE:
            pass  # BaseUnit stays vanilla (the Republic uses the soviet slot)
        extend_list(g, 'HarvesterUnit', 'REPHARV')
        extend_list(g, 'PadAircraft', 'REPBEAG')

    # ------------------------------------------------------------------
    # [Countries] - vanilla YR holds exactly ten countries, so the new
    # faction takes over the Cuban slot (index 7) instead of adding one.
    # ------------------------------------------------------------------
    c = sec['COUNTRIES']
    # [Countries] stays untouched: the engine only holds ten countries and the
    # hard coded per-country tables are indexed by this list.

    # ------------------------------------------------------------------
    # [Sides] - left exactly as stock: the Republic replaces the country slot
    # that is already a member of the Soviet side, so nothing to change here
    # ------------------------------------------------------------------
    _ = sec['SIDES']

    # ------------------------------------------------------------------
    # strip the replaced country from every original Owner / ForbiddenHouses
    # list, otherwise the Republic would silently inherit the whole Soviet
    # army (every Soviet object lists Cuba as an owner)
    # ------------------------------------------------------------------
    # the side's 'default power plant' must be ownable by the Republic,
    # otherwise house setup crashes with a null pointer
    _g = sec.get('GENERAL')
    if _g is not None:
        for _k in ('GDIPowerPlant',):
            _cur = get_key(_g, _k) or ''
            if False:
                set_key(_g, _k, _cur + ',REPPOWR')

    # the harvester's unloading dummy keeps its stock dock list (the Republic
    # uses the stock refinery now)

    # the Republic builds on the stock allied construction yard / MCV
    def _names(secname):
        out = set()
        for line in (sec.get(secname) or []):
            s = line.split(';')[0].strip()
            if '=' in s:
                v = s.split('=', 1)[1].strip().upper()
                if v:
                    out.add(v)
        return out
    _bldg_names = _names('BUILDINGTYPES')
    _unit_names = _names('INFANTRYTYPES') | _names('VEHICLETYPES') | _names('AIRCRAFTTYPES')
    stripped = 0
    for name, body in ([] if (SAFE or NOSTRIP) else sections):
        if name.upper() in ('COUNTRIES', 'SIDES', 'CONFEDERATION'):
            continue
        if name.upper() in UNLOAD_FORMS:
            continue
        if FORBID_LIST and name.upper() not in FORBID_LIST:
            continue
        if FORBID_ONLY:
            _isb = name.upper() in _bldg_names
            _isu = name.upper() in _unit_names
            if FORBID_ONLY == 'bldg' and not _isb:
                continue
            if FORBID_ONLY == 'unit' and not _isu:
                continue
        own = get_key(body, 'Owner') or ''
        if OWNER.upper() not in own.upper():
            continue
        if STRIPMODE == 'forbid':
            # additive variant: keep Owner untouched and exclude the Republic
            # with ForbiddenHouses instead (removing it from Owner seems to
            # upset the engine when that country is played)
            fh = get_key(body, 'ForbiddenHouses')
            if fh is None:
                set_key(body, 'ForbiddenHouses', OWNER)
            elif OWNER.upper() not in fh.upper():
                set_key(body, 'ForbiddenHouses', fh + ',' + OWNER)
            stripped += 1
            continue
        for i, line in enumerate(body):
            m = re.match(r'^(\s*)(Owner|ForbiddenHouses)\s*=\s*(.*)$', line, re.I)
            if not m:
                continue
            raw = m.group(3)
            items = [x.strip() for x in raw.split(';')[0].split(',') if x.strip()]
            if not any(x.upper() == 'CONFEDERATION' for x in items):
                continue
            keep = [x for x in items if x.upper() != 'CONFEDERATION']
            if not keep:
                raise SystemExit(f'!! [{name}] {m.group(2)} would become empty')
            tail = ''
            if ';' in line:
                tail = '   ' + line[line.index(';'):]
            body[i] = f'{m.group(1)}{m.group(2)}={",".join(keep)}{tail}'
            stripped += 1
    print('owner lists rewritten:', stripped)
    if FORBID_ONLY == 'bldg' or FORBID_LIST:
        _cand = sorted(n for n, b in sections
                       if n.upper() in _bldg_names and n.upper() not in UNLOAD_FORMS
                       and OWNER.upper() in (get_key(b, 'Owner') or '').upper())
        print('building candidates:', len(_cand))
        print('|'.join(_cand))

    # ------------------------------------------------------------------
    # [AI]
    # ------------------------------------------------------------------
    # These lists are global and the engine needs at least one *ownable* entry
    # per role for every house: without a Republic entry the Republic house has
    # no valid "power plant"/"barracks"... and the game crashes at start
    # (EXCEPTION_ACCESS_VIOLATION at 004F671D).  The Republic's own buildings are
    # appended at the END, so every other faction keeps picking its stock entry.
    ai = sec['AI']
    if not SAFE and not NOLISTS:
        # all [AI] build lists stay vanilla: they are GLOBAL, every AI house
        # reads them, and Republic entries there made foreign AIs build
        # Republican structures and stall their own production
        pass

    # the AI hoards these two and, after capturing a factory, can build
    # the other faction's one as well - make the stock copies unbuildable
    # (the Republic's REPBFRT / REPSCHP are separate and stay buildable)
    AI_SPAM_UNITS = ('BFRT', 'SCHP')
    for _n in AI_SPAM_UNITS:
        _b = sec.get(_n)
        if _b is not None:
            set_key(_b, 'TechLevel', '-1')

    # the Republic builds its own MCV (REPMCV); hide the stock soviet one
    EXTRA_UNIT_FORBID = ('SMCV',)
    for _n in EXTRA_UNIT_FORBID:
        _b = sec.get(_n)
        if _b is not None:
            _fh = get_key(_b, 'ForbiddenHouses') or ''
            if 'Confederation' not in _fh:
                set_key(_b, 'ForbiddenHouses', (_fh + ',Confederation') if _fh else 'Confederation')

    COUNTRY_ONLY = SAFE or os.environ.get('REPUB_COUNTRY_ONLY') == '1'

    if _subset:
        _keep_b = 'bldg' in _subset
        _keep_i = 'inf' in _subset
        _keep_v = 'veh' in _subset
        _keep_a = 'air' in _subset
        BUILDINGS[:] = BUILDINGS if _keep_b else []
        INFANTRY[:] = INFANTRY if _keep_i else []
        VEHICLES[:] = VEHICLES if _keep_v else []
        AIRCRAFT[:] = AIRCRAFT if _keep_a else []

    if STOCKBASE:
        BUILDINGS[:] = [x for x in BUILDINGS if x[0] != 'REPCNST']
        VEHICLES[:] = [x for x in VEHICLES if x[0] != 'REPMCV']
        BUILDINGS[:] = [(a, b, c.replace('REPCNST', 'GACNST'), d) for a, b, c, d in BUILDINGS]
        INFANTRY[:] = [(a, b, c.replace('REPCNST', 'GACNST'), d) for a, b, c, d in INFANTRY]
        VEHICLES[:] = [(a, b, c.replace('REPCNST', 'GACNST'), d) for a, b, c, d in VEHICLES]
        AIRCRAFT[:] = [(a, b, c.replace('REPCNST', 'GACNST'), d) for a, b, c, d in AIRCRAFT]
        # let the Republic own the stock allied yard and MCV
        for _n, _k in (('GACNST', 'Owner'), ('AMCV', 'Owner')):
            _b = sec.get(_n)
            if _b is not None:
                _cur = get_key(_b, _k) or ''
                if 'Confederation' not in _cur:
                    set_key(_b, _k, _cur + ',Confederation' if _cur else 'Confederation')

    # REP buildings that would duplicate a stock soviet building
    DUP_BUILDINGS = {
        'REPHAND', 'REPREFN', 'REPWEAP', 'REPDEPT', 'REPTECH',
        'REPYARD', 'REPBNKR', 'REPTESLA', 'REPFLAK', 'REPNRCT', 'REPINDP', 'REPMISL',
        'REPCNST',
    }
    BUILDINGS[:] = [x for x in BUILDINGS if x[0] not in DUP_BUILDINGS]

    _ids = [x.strip().upper() for x in os.environ.get('REPUB_IDS', '').split(',') if x.strip()]
    if _ids:
        BUILDINGS[:] = [x for x in BUILDINGS if x[0] in _ids]
        INFANTRY[:] = [x for x in INFANTRY if x[0] in _ids]
        VEHICLES[:] = [x for x in VEHICLES if x[0] in _ids]
        AIRCRAFT[:] = [x for x in AIRCRAFT if x[0] in _ids]

    _rng = os.environ.get('REPUB_BLDG_RANGE', '')
    if _rng:
        _s, _e = [int(x) for x in _rng.split(':')]
        BUILDINGS[:] = BUILDINGS[_s:_e]

    # ------------------------------------------------------------------
    # type lists
    # ------------------------------------------------------------------
    if not COUNTRY_ONLY:
        append_types(sec['BUILDINGTYPES'], [b[0] for b in BUILDINGS])
        append_types(sec['INFANTRYTYPES'], [b[0] for b in INFANTRY])
        append_types(sec['VEHICLETYPES'], [b[0] for b in VEHICLES])
        append_types(sec['AIRCRAFTTYPES'], [b[0] for b in AIRCRAFT])

    # ------------------------------------------------------------------
    # country definition: rebrand the slot we took over
    # ------------------------------------------------------------------
    new = []
    for idx, (name, body) in enumerate(sections):
        if name.upper() == 'CONFEDERATION':
            cb = list(body)
            for k, v in [('UIName', 'Name:Republic'), ('Suffix', 'Soviet'),
                         ('Prefix', 'B'), ('Color', 'DarkBlue'),
                         ('Multiplay', 'yes'), ('Side', 'Nod'), ('SmartAI', 'yes')]:
                set_key(cb, k, v)
            # the section keeps its id so every hard coded engine table
            # (flags, loading screens, briefs) still resolves
            sections[idx] = (name, cb)
            break
    else:
        raise SystemExit('!! missing [Confederation] section')

    def make(new_id, donor, prereq, overrides, kind):
        body0 = sec.get(donor.upper())
        if body0 is None:
            raise SystemExit(f'!! missing donor section {donor}')
        body = list(body0)
        del_key(body, 'RequiredHouses')
        set_key(body, 'ForbiddenHouses', OTHER_HOUSES)
        del_key(body, 'PrerequisiteOverride')
        image = get_key(body0, 'Image') or donor
        set_key(body, 'Image', image)
        for k, v in overrides.items():
            if v == '':
                del_key(body, k)
            else:
                set_key(body, k, v)
        set_key(body, 'Owner', OWNER)
        if not NOBPS:
            set_key(body, 'AIBasePlanningSide', '1')
        if 'ConstructionYard' not in (get_key(body, 'ConstructionYard') or ''):
            set_key(body, 'AIBuildThis', 'no')
        if prereq:
            set_key(body, 'Prerequisite', prereq)
        else:
            del_key(body, 'Prerequisite')
        set_key(body, 'Name', f'{REP} {get_key(body0, "Name") or donor}')
        new.append('\n' + f'; --- {LABEL.get(new_id, new_id)} ---\n[{new_id}]' + '\n' + '\n'.join(body))

    for t in ([] if COUNTRY_ONLY else BUILDINGS):
        make(t[0], t[1], t[2], t[3], 'building')
    for t in ([] if COUNTRY_ONLY else INFANTRY):
        make(t[0], t[1], t[2], t[3], 'infantry')
    for t in ([] if COUNTRY_ONLY else VEHICLES):
        make(t[0], t[1], t[2], t[3], 'vehicle')
    for t in ([] if COUNTRY_ONLY else AIRCRAFT):
        make(t[0], t[1], t[2], t[3], 'aircraft')

    new.append(NEW_TAIL)

    out = list(pre)
    for name, body in sections:
        out.append(f'[{name}]')
        out.extend(body)
    out.extend(new)
    text = '\n'.join(out)
    if not text.endswith('\n'):
        text += '\n'
    text = text.replace('\r\n', '\n').replace('\n', '\r\n')
    text = prune_dangling(text)
    io.open(OUT, 'w', encoding='latin1', newline='').write(text)
    print(f'wrote {OUT} ({len(text)} bytes)')


LABEL = {
    'REPCNST': 'Construction Yard',
    'REPPOWR': 'Power Plant',
    'REPHAND': 'Barracks',
    'REPRADR': 'Airforce Command',
    'REPWEAP': 'War Factory',
    'REPDEPT': 'Service Depot',
    'REPTECH': 'Battle Lab',
    'REPYARD': 'Shipyard',
    'REPILL': 'Pill Box',
    'REPBNKR': 'Battle Bunker',
    'REPGUN': 'Gattling Cannon',
    'REPTBNK': 'Tank Bunker',
    'REPRIS': 'Prism Tower',
    'REPTESLA': 'Tesla Coil',
    'REPSAM': 'Patriot Missile',
    'REPFLAK': 'Flak Cannon',
    'REPNRCT': 'Nuclear Reactor',
    'REPINDP': 'Industrial Plant',
    'REPCOM': 'Robot Control Center',
    'REPOREP': 'Ore Purifier',
    'REPSAT': 'Spy Satellite',
    'REPGAP': 'Gap Generator',
    'REPMISL': 'Nuclear Missile Silo',
    'REPCSPH': 'Chronosphere',
    'REPWEAT': 'Weather Control Device',
    'REPPLA': 'PLA Infantry',
    'REPENG': 'Engineer',
    'REPJJ': 'Rocketeer',
    'REPSHK': 'Tesla Trooper',
    'REPDOG': 'Attack Dog',
    'REPCLEG': 'Chrono Legionnaire',
    'REPCCOM': 'Chrono Commando',
    'REPTANY': 'Tanya',
    'REPBORIS': 'Boris',
    'REPSPY': 'Spy',
    'REPLUNR': 'Lunar Rocketeer',
    'REPMCV': 'MCV',
    'REPHTNK': 'Rhino Tank',
    'REPGATT': 'Gattling Tank',
    'REPHTK': 'Flak Track',
    'REPV3': 'V3 Launcher',
    'REPFV': 'IFV',
    'REPDRON': 'Terror Drone',
    'REPSHAD': 'Nighthawk',
    'REPROBO': 'Robot Tank',
    'REPHARV': 'War Miner',
    'REPDEST': 'Destroyer',
    'REPDLPH': 'Dolphin',
    'REPSQD': 'Giant Squid',
    'REPSUB': 'Attack Sub',
    'REPTS': 'Armored Transport',
    'REPAEGIS': 'Aegis Cruiser',
    'REPCARRIER': 'Aircraft Carrier',
    'REPDRED': 'Dreadnought',
    'REPZEP': 'Kirov Airship',
    'REPAPOC': 'Apocalypse',
    'REPBFRT': 'Battle Fortress',
    'REPSCHP': 'Siege Chopper',
    'REPBEAG': 'Black Eagle',
    'REPMGTK': 'Mirage Tank',
    'REPSREF': 'Prism Tank',
}

if __name__ == '__main__':
    main()
