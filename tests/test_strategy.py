from bluff_benchmark.strategy import BenchmarkPolicy
from bluff_benchmark.knowledge import claim_is_impossible
from bluff_benchmark import protocol


def test_multideck_impossibility_and_finite_wire():
    observation = {"game_config": {"decks": 8}, "hand": [{"rank": "K"}] * 29}
    assert not claim_is_impossible(observation, {"claimed_rank": "K", "count": 3})
    assert claim_is_impossible(observation, {"claimed_rank": "K", "count": 4})
    assert protocol.parse_line('{"checkpoint":1e999}')[1] == "non-finite number"


def test_impossible_claim_is_challenged():
    observation = {"phase":"CHALLENGE","pending_claim":{"claimed_rank":"K","count":3},"hand":[{"rank":"K"},{"rank":"K"}],"pile_size":3}
    assert BenchmarkPolicy(1).select(observation)[0] == {"type":"challenge"}


def test_place_is_structured():
    observation = {"phase":"PLACE","hand":[{"card_ref":"h0","rank":"A"},{"card_ref":"h1","rank":"A"}]}
    action, _ = BenchmarkPolicy(1).select(observation)
    assert action["type"] == "place"
    assert action["card_refs"] == ["h0", "h1"]
