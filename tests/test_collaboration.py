import json
import tempfile
import unittest
from pathlib import Path

from ai_generator import RuleBasedGenerator
from collaboration import MODES, collaborate, remember, score, targets
from composition import Composition, NoteEvent, human_note_duration, validate_timeline
from vinyl_view import restore_composition


class Takes:
    def __init__(self):
        self.calls = 0

    def generate_continuation(self, composition, note, duration, bpm):
        self.last_timeline_diagnostics = {"take": self.calls}
        pitches = [(42, 48, 47), (60, 64, 67), (79, 81, 80)][self.calls]
        self.calls += 1
        start = composition.end_time + human_note_duration(bpm)
        return [NoteEvent(p, start+i*.2, .15) for i, p in enumerate(pitches)]


class CollaborationTests(unittest.TestCase):
    def test_recurring_motif_survives_restore_and_tracks_edits(self):
        c = Composition()
        for note in "CEGCEGD":
            c.add_interaction(note, [], 1, 100)
        self.assertEqual(remember(c, "A").motif, (60,64,67))
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "old.json"
            path.write_text(json.dumps(c.to_dict()))
            restored = restore_composition(path)
        self.assertEqual(remember(c, "A"), remember(restored, "A"))
        restored.undo()
        restored.undo()
        self.assertEqual(remember(restored, "A").motif, (60,64,69))
        restored.clear()
        self.assertEqual(remember(restored, "D").motif, (62,))

    def test_only_winner_and_matching_diagnostics_returned(self):
        c = Composition()
        for note in "CE":
            c.add_interaction(note, [], 1, 100)
        before = c.to_dict()["events"]
        model = Takes()
        reply, info, diag = collaborate(model,c,"G",1,100,"Follow",0,.75)
        self.assertEqual(model.calls, 3)
        self.assertEqual([e.pitch for e in reply], [60,64,67])
        self.assertEqual(info["selected"], 1)
        self.assertEqual(diag["take"], 1)
        self.assertEqual(max(info["scores"]), info["scores"][1])
        self.assertEqual(before, c.to_dict()["events"])

    def test_modes_and_timing(self):
        c = Composition()
        c.add_interaction("C", [], 1, 100)
        memory = remember(c, "E")
        self.assertEqual(len({tuple(targets(memory,64,m,4)) for m in MODES}), 6)
        for mode in MODES:
            for freedom in (0,50,100):
                with self.subTest(mode=mode, freedom=freedom):
                    reply, info, _ = collaborate(Takes(),c,"E",1,100,mode,freedom,.75)
                    self.assertTrue(validate_timeline(reply,c.end_time+human_note_duration(100))["valid"])
                    self.assertEqual(len(info["scores"]), 4)
                    self.assertEqual(info["effective_temperature"], {0:.4875,50:.75,100:1.0125}[freedom])
                    if mode == "Resolve":
                        self.assertEqual(reply[-1].pitch,64)

    def test_freedom_rewards_novelty(self):
        memory = remember(Composition(), "C")
        def difference(freedom):
            def rating(p):
                return score([NoteEvent(p,0,.2)],memory,60,"Develop",freedom,1)
            return rating(64) - rating(60)
        self.assertGreater(difference(100), difference(0))

    def test_fallback_is_ranked(self):
        reply, info, _ = collaborate(RuleBasedGenerator(),Composition(),"F",1,100,
                                     "Resolve",50,.75,learned=False)
        self.assertEqual(len(info["scores"]),2)
        self.assertEqual(reply[-1].pitch,65)
