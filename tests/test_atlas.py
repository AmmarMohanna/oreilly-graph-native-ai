from copy import deepcopy
from pathlib import Path
import networkx as nx
import pytest
import atlas

@pytest.fixture
def case():
    return atlas.load_case(Path(__file__).resolve().parents[1] / "data")

def test_sources_and_identity(case):
    tables, _, _ = case
    graph = atlas.build_entity_view(tables)
    assert graph.nodes['E001']['label'] == 'Sara Lee'
    assert graph.nodes['E004']['label'] == 'Sarah Lee'
    assert atlas.owner_from_table(tables) == atlas.owner_from_graph(graph)
    broken = nx.relabel_nodes(graph, {'E001':'E004'}, copy=True)
    broken.nodes['E004']['label'] = 'Sarah Lee'
    assert atlas.validate_owner(broken, tables)['Result'] == 'FAIL'

@pytest.mark.parametrize('mode', ['absent', 'duplicate'])
def test_owner_cardinality(case, mode):
    tables, _, _ = case
    graph = atlas.build_entity_view(tables)
    if mode == 'absent':
        graph.remove_edge('E001', 'P001', 'OWNS')
    else:
        graph.add_edge('E002', 'P001', relation='OWNS', source='injected')
    assert atlas.validate_owner(graph, tables)['Result'] == 'FAIL'

@pytest.mark.parametrize('viewer,allowed', [('E003', True),('E002', True),('E005',False),('guest',False)])
def test_private_sources(case, viewer, allowed):
    tables, annotations, claims = case
    events = atlas.build_event_view(tables, annotations, claims)
    assert atlas.can_read_thread(events, 'T106', viewer) is allowed
    assert ('T106' in set(atlas.source_messages(tables, events, viewer).thread_id)) is allowed
    if viewer == 'guest':
        assert atlas.technical_contacts(events, viewer).empty

def test_technical_contacts_exclude_welcome_and_dm(case):
    tables, annotations, claims = case
    events = atlas.build_event_view(tables, annotations, claims)
    result = atlas.technical_contacts(events, 'E003')
    assert set(result.thread) == {'T101','T102','T103'}
    assert set(result.employee_id) == {'E002'}

def test_cutoff_excludes_future_evidence(case):
    tables, annotations, claims = case
    events = atlas.build_event_view(tables, annotations, claims, '2026-05-21')
    assert 'C01' in events and 'C02' not in events
    assert atlas.visible_threads(events, 'E003') == []
    assert atlas.launch_target(claims, '2026-05-01') is None
    assert atlas.launch_target(claims, '2026-05-21')['quarter'] == '2026-Q3'
    assert atlas.launch_target(claims)['quarter'] == '2026-Q4'

def test_transfer_boundary_and_source_preservation(case):
    tables, _, _ = case
    history = atlas.initial_history(tables)
    original = deepcopy(history)
    changed = atlas.transfer_owner(history)
    assert atlas.historical_owner(changed, '2026-10-31')['employee_id'] == 'E001'
    assert atlas.historical_owner(changed, '2026-11-01')['employee_id'] == 'DEMO-DANIEL'
    assert history == original
    assert atlas.owner_from_table(tables)['employee_id'] == 'E001'
    with pytest.raises(ValueError):
        atlas.historical_owner(changed, '2023-01-01')
    with pytest.raises(ValueError):
        atlas.transfer_owner(history, '2024-01-01')
