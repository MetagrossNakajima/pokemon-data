"""Validate the release without fetching any upstream data. Used before R2 publication."""
import json
from pathlib import Path

root=Path(__file__).resolve().parents[2]
data = {name: json.loads((root/f'data/v1/{name}.json').read_text()) for name in ['pokemons', 'moves', 'abilities', 'types']}
data['learnsets'] = json.loads((root/'data/v1/learnset.json').read_text())
data['typeChart'] = json.loads((root/'data/v1/type-chart.json').read_text())
assert 'TypeNull' in data['pokemons'] and 'Type:Null' not in data['pokemons']
languages = json.loads((root/'data/v1/language-maps/pokemons.json').read_text())
for key, symbol in [('Nidoran-F', '♀'), ('Nidoran-M', '♂')]:
    assert data['pokemons'][key]['en'] == languages[key]['en'] == 'Nidoran' + symbol
    assert 'Nidoran' + symbol not in data['pokemons']
    for version in ['v2', 'champions']:
        assert (root/f'icons/{version}/pokemons/{key}.webp').is_file()
assert data['moves']['ExpandingForce']['target'] == 'single'
moves = data['moves']
assert len(moves) == 929
assert sum(m['target'] == 'allAdjacent' for m in moves.values()) == 16
assert moves['RockSlide']['target'] == 'allOpponents'
assert moves['BulletPunch']['punch'] and moves['UpperHand']['sheerForce']
assert 'punch' not in moves['UpperHand'] and 'sheerForce' not in moves['BulletPunch']
assert moves['BodyPress']['offensiveStat'] == 'Def'
assert moves['Acrobatics']['doublePowerCondition'] == 'noItem'
assert moves['FoulPlay']['offensiveSource'] == 'defender'
assert moves['Psyshock']['defensiveStat'] == 'Def'
assert moves['SacredSword']['ignoreDefensive']
assert moves['FlowerTrick']['alwaysCrit']
assert moves['FlyingPress']['additionalEffectivenessType'] == 'Flying'
assert moves['ExtremeSpeed']['priority'] == 2
assert data['learnsets'].keys()==data['pokemons'].keys()
for key,p in data['pokemons'].items():
    assert type(p['champions']) is bool, key
    assert set(p['abilities'])<=data['abilities'].keys(), key
    assert set(p['types'])<=data['types'].keys(), key
    assert p['champions'] or not data['learnsets'][key], key
    for m in data['learnsets'][key]: assert data['moves'][m]['champions'], (key,m)
for key,m in data['moves'].items():
    assert type(m['champions']) is bool,key
    assert type(m['priority']) is int, key
    assert m.get('offensiveStat', 'Atk') in ('Atk','Def','Spa'), key
    assert m.get('defensiveStat', 'Def') in ('Def','Spd'), key
    for flag in ('alwaysCrit','ignoreDefensive','punch','sound','sharpness','bite','pulse','recoil','sheerForce'):
        assert flag not in m or m[flag] is True, (key,flag)
    assert m['type'] in data['types'],key
    assert 'ja' in m['description'] and 'en' in m['description'],key
assert data['abilities']['SpecialOrder']['ja'] == 'とくじょう'
assert data['abilities']['SpecialOrder']['en'] == 'Special Order'
assert data['abilities']['WaveShield']['en']=='Aura Guard'
assert data['moves']['Protect']['pp']==5
assert data['learnsets']['Meowstic'] != data['learnsets']['Meowstic-F']
assert data['learnsets']['Meowstic-Mega'] == data['learnsets']['Meowstic']
assert data['learnsets']['Meowstic-F-Mega'] == data['learnsets']['Meowstic-F']
for base in ['Meowstic', 'Meowstic-F', 'Tatsugiri', 'Tatsugiri-Droopy', 'Tatsugiri-Stretchy']:
    key = base + '-Mega'
    mega = data['pokemons'][key]
    assert mega['baseForm'] == base and mega['formType'] == 'mega'
    assert languages[key]['ja'] == mega['ja']
    if base.startswith('Tatsugiri'):
        assert mega['abilities'] == ['SpecialOrder']
        assert data['pokemons'][base]['abilities'] == ['Commander', 'StormDrain']
    else:
        assert mega['abilities'] == ['Trace']
    for version in ['v2', 'champions']:
        assert (root/f'icons/{version}/pokemons/{key}.webp').is_file()
assert len(data['typeChart'])==18
assert data['typeChart'].keys() == data['types'].keys()
for row in data['typeChart'].values():
    assert row.keys() == data['types'].keys()
    assert all(value in (0, 0.5, 1, 2) for value in row.values())
print(f'Validated {len(data["pokemons"])} Pokémon, {len(data["moves"])} moves')
