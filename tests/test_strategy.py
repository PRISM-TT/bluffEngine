from bluff_benchmark.strategy import BenchmarkPolicy


def test_impossible_claim_is_challenged():
    observation = {"phase":"CHALLENGE","pending_claim":{"claimed_rank":"K","count":3},"hand":[{"rank":"K"},{"rank":"K"}],"pile_size":3}
    assert BenchmarkPolicy(1).select(observation)[0] == {"type":"challenge"}


def test_place_is_structured():
    observation = {"phase":"PLACE","hand":[{"card_ref":"h0","rank":"A"},{"card_ref":"h1","rank":"A"}]}
    action, _ = BenchmarkPolicy(1).select(observation)
    assert action["type"] == "place"
    assert action["card_refs"] == ["h0", "h1"]
