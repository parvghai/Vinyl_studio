"""Session-local musical memory and selection of single-voice replies."""
from collections import Counter
from dataclasses import dataclass, replace
from statistics import mean

from composition import human_note_duration, validate_timeline
from config import MAJOR_INTERVALS, note_to_midi

MODES = {
    "Follow": "Echo your notes",
    "Develop": "Vary your motif",
    "Answer": "Reply in the opposite direction",
    "Surprise": "Explore unfamiliar notes",
    "Contrast": "Change register and pace",
    "Resolve": "Land on your cue",
}
NAMES = "C C# D D# E F F# G G# A A# B".split()


@dataclass(frozen=True)
class Memory:
    motif: tuple
    recent: tuple
    direction: int
    density: float
    register: float


def remember(composition, note):
    """Recall the most repeated three-cue pattern, preferring recent ties."""
    history = composition.interactions
    cues = [note_to_midi(turn.human_note) for turn in history] + [note_to_midi(note)]
    triples = Counter(zip(cues, cues[1:], cues[2:]))
    motif = max((tuple(cues[i:i+3]) for i in reversed(range(len(cues)-2))),
                key=triples.get, default=tuple(cues))
    recent = [e.pitch for turn in history[-4:] for e in turn.events if e.source == "ai"]
    beats = sum(turn.duration * turn.bpm / 60 for turn in history[-4:])
    direction = 1 if len(cues) < 2 or cues[-1] >= cues[-2] else -1
    return Memory(motif, tuple(recent[-16:]), direction, len(recent) / beats if beats else 2,
                  mean(recent) if recent else cues[-1])


def targets(memory, cue, mode, count):
    """Pitch landmarks for a fourth, motif-guided variation of the first take."""
    motif = memory.motif
    sign = memory.direction
    away = -1 if memory.register >= cue else 1
    patterns = {
        "Follow": motif,
        "Develop": tuple(cue + p - motif[0] for p in motif[1:]) + (cue + sign * 2,),
        "Answer": tuple(cue - sign * step for step in (3, 5, 2, 0)),
        "Surprise": tuple(cue + away * step for step in (6, 9, 2, 7)),
        "Contrast": tuple(cue + away * step for step in (12, 9, 7, 9)),
        "Resolve": (cue + 7, cue + 4, cue + 2, cue),
    }
    pattern = patterns[mode]
    if mode == "Resolve":
        return [pattern[(i-count) % len(pattern)] for i in range(count)]
    return [pattern[i % len(pattern)] for i in range(count)]


def repitch(event, pitch):
    return replace(event, pitch=pitch, label=NAMES[pitch % 12])


def score(events, memory, cue, mode, freedom, beats):
    pitches = [e.pitch for e in events]
    desired = targets(memory, cue, mode, len(events))
    fit = mean(max(0, 1-abs(p-q)/9) for p, q in zip(pitches, desired))
    steps = [abs(p-q) for p, q in zip([cue]+pitches, pitches)]
    smooth = mean(max(0, 1-max(0, step-4)/10) for step in steps)
    familiar = {p % 12 for p in (*memory.recent, *memory.motif, cue)}
    novelty = mean(p % 12 not in familiar for p in pitches)
    harmony = mean((p-cue) % 12 in (0, 3, 4, 5, 7, 8, 9) for p in pitches)
    density = len(events) / beats
    rhythm = min(density, memory.density) / max(density, memory.density)
    if mode == "Contrast":
        rhythm = 1 - rhythm
    if mode == "Surprise":
        fit = .4 * fit + .6 * novelty
    if mode == "Resolve":
        fit = .5 * fit + .5 * (pitches[-1] == cue)
    repeats = sum(step == 0 for step in steps[1:]) / len(events)
    # Retain some cue and mode influence even at maximum freedom.
    f = freedom / 100
    return ((.48-.24*f)*fit + (.18-.10*f)*harmony + .14*smooth
            + .12*rhythm + .08*(cue in pitches) + .34*f*novelty - .18*repeats)


def collaborate(generator, composition, note, duration, bpm, mode, freedom, temperature,
                *, learned=True):
    """Only the winner leaves this function. Never append speculative turns."""
    memory = remember(composition, note)
    cue = note_to_midi(note)
    boundary = composition.end_time + human_note_duration(bpm)
    effective = round(min(1.5, max(.2, temperature * (.65 + freedom * .007))), 4)
    takes = []
    diagnostics = []
    if learned:
        generator.temperature = effective
    for _ in range(3 if learned else 1):
        events = generator.generate_continuation(composition, note, duration, bpm)
        if events and all(e.source == "ai" for e in events) and validate_timeline(
                events, boundary)["valid"]:
            takes.append(events)
            diagnostics.append(getattr(generator, "last_timeline_diagnostics", None))
    if not takes:
        raise ValueError("No valid musical reply")
    # Keep the model's timing, articulation and dynamics. Choose between
    # actual sampled and motif notes instead of averaging unrelated pitches.
    original = takes[0]
    guide = targets(memory, cue, mode, len(original))
    variation = []
    for i, (event, pitch) in enumerate(zip(original, guide)):
        if i % 2 and freedom >= 40 and abs(event.pitch-pitch) <= 3+freedom/12:
            pitch = event.pitch
        elif mode != "Surprise" and pitch % 12 not in MAJOR_INTERVALS:
            pitch += 1 if event.pitch > pitch else -1
        variation.append(repitch(event, pitch))
    takes.append(variation)
    diagnostics.append(diagnostics[0])
    if mode == "Resolve":
        for take in takes:
            take[-1] = repitch(take[-1], cue)
    scores = [score(take, memory, cue, mode, freedom, duration*bpm/60) for take in takes]
    # Avoid favoring a constructed variation just because it matches its
    # own landmarks. At high freedom reward keeping the learned melody.
    edits = mean(min(1, abs(a.pitch-b.pitch)/6) for a,b in zip(original, variation))
    scores[-1] -= edits * freedom * .0028
    winner = max(range(len(takes)), key=scores.__getitem__)
    settings = dict(mode=mode, freedom=freedom, effective_temperature=effective,
                    motif=list(memory.motif), scores=[round(s, 6) for s in scores],
                    selected=winner, guided=winner == len(takes)-1)
    return takes[winner], settings, diagnostics[winner]
