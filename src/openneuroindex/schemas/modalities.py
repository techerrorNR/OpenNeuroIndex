"""Controlled display vocabulary for modality filters.

Source records may retain additional labels; this vocabulary is only the
project's normalized search and UI vocabulary.
"""

SUPPORTED_MODALITIES = (
    "EEG",
    "fMRI",
    "MRI",
    "MEG",
    "Neural spikes",
    "Electrophysiology",
    "Behavioural",
)

_ALIASES = {
    "eeg": "EEG",
    "fmri": "fMRI",
    "functional mri": "fMRI",
    "mri": "MRI",
    "meg": "MEG",
    "neural spikes": "Neural spikes",
    "spikes": "Neural spikes",
    "electrophysiology": "Electrophysiology",
    "ephys": "Electrophysiology",
    "behavioural": "Behavioural",
    "behavioral": "Behavioural",
}


def canonical_modality(value: str) -> str:
    """Return the normalized display label, or the original unknown label."""
    clean = " ".join(value.split())
    return _ALIASES.get(clean.casefold(), clean)
