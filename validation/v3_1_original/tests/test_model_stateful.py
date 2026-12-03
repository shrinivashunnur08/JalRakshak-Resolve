"""Reference-model exploration, independent of the real HTTP/SQLite integration tests.
F1–F18 inspired event sequences. Import hypothesis to enumerate varied legal paths.
"""
from dataclasses import dataclass
from random import Random

@dataclass
class Ref:
    version:int=1
    approved_version:int=0
    state:str='PROPOSED'
    committed:int=0
    release_verified:bool=False
    unknown:bool=False
    def step(self,event):
        if event=='readback' and self.state=='PROPOSED':self.state='AWAITING_APPROVAL'
        elif event=='approve' and self.state=='AWAITING_APPROVAL':
            self.approved_version=self.version;self.state='APPROVED'
        elif event=='submit' and self.state=='APPROVED' and self.approved_version==self.version:self.state='SUBMITTING'
        elif event=='timeout' and self.state=='SUBMITTING':self.state='UNCONFIRMED';self.unknown=True
        elif event=='external_success' and self.state in ('SUBMITTING','UNCONFIRMED'):
            self.committed=1;self.unknown=False;self.state='INVALIDATED' if self.version!=self.approved_version else 'COMMITTED'
        elif event=='correct':
            self.version+=1
            if self.state in ('PROPOSED','AWAITING_APPROVAL','APPROVED'):self.state='CANCELLED'
            if self.state=='COMMITTED':self.state='INVALIDATED'
        elif event=='compensate' and self.state=='INVALIDATED':self.state='COMPENSATING'
        elif event=='release_ok' and self.state=='COMPENSATING':self.release_verified=True;self.state='COMPENSATED'
        elif event=='lookup_unavailable' and self.state=='UNCONFIRMED':self.unknown=True
        assert self.committed in (0,1)
        assert not(self.state=='CANCELLED' and self.unknown)
        assert not(self.state=='COMPENSATED' and not self.release_verified)
        assert not(self.state=='APPROVED' and self.approved_version!=self.version)

EVENTS=['readback','approve','submit','timeout','external_success','correct','compensate','release_ok','lookup_unavailable']

def test_reference_deterministic_seeded_sequences():
    for seed in range(400):
        rng=Random(seed);x=Ref()
        for _ in range(25):x.step(rng.choice(EVENTS))


def test_reference_bounded_all_sequences_of_four_events():
    from itertools import product
    for events in product(EVENTS, repeat=4):
        x=Ref()
        for event in events:x.step(event)


def test_hypothesis_stateful_if_installed():
    import pytest
    pytest.importorskip('hypothesis',reason='Hypothesis cannot be installed in offline build environment; install from pinned requirements-dev.txt to run this test')
    from hypothesis import given,settings,strategies as st
    @settings(max_examples=80,deadline=None)
    @given(st.lists(st.sampled_from(EVENTS),min_size=0,max_size=30))
    def check_sequence(events):
        x=Ref()
        for event in events:x.step(event)
    check_sequence()
