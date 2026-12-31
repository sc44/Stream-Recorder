#! /usr/bin/env python3

import datetime
import json
import os
import re
import threading
import time
import tkinter as tk
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from tkinter import filedialog
from typing import Any, List, Optional
import copy

import customtkinter as ctk
# --- CTK6_CORNER_FIX ---
try:
    from customtkinter.windows.widgets.core_rendering import DrawEngine as _CTkDrawEngine
    if hasattr(_CTkDrawEngine, 'preferred_drawing_method'):
        _CTkDrawEngine.preferred_drawing_method = 'circle_shapes'
    _orig_draw_rrect = _CTkDrawEngine.draw_rounded_rect_with_border
    def _ctk6_draw_rrect(self, width, height, corner_radius, border_width, overwrite_preferred_drawing_method=None):
        if getattr(self, 'preferred_drawing_method', None) != 'circle_shapes':
            self.preferred_drawing_method = 'circle_shapes'
        if height <= 12:
            return _orig_draw_rrect(self, width, height, corner_radius, border_width, overwrite_preferred_drawing_method)
        if overwrite_preferred_drawing_method in ('font_shapes', 'polygon_shapes', None):
            overwrite_preferred_drawing_method = 'circle_shapes'
        return _orig_draw_rrect(self, width, height, corner_radius, border_width, overwrite_preferred_drawing_method)
    _CTkDrawEngine.draw_rounded_rect_with_border = _ctk6_draw_rrect
except Exception as _e:
    print('[WARN] CTK6_CORNER_FIX:', _e)

# --- CTK6_POLYGON_CORNER_FIX ---

    pass
import numpy as np
import sounddevice as sd

try:
    from smrtstm2_loader import load_smartstim2_file as _load_smartstim2_file_module
except ImportError:
    _load_smartstim2_file_module = None

try:
    import soundfile as sf
except ImportError:
    sf = None

APP_VERSION = "3.0"
APP_CREATOR = "sc44"
VALID_LOOP_KEYS = ("off", "track", "session")
VALID_LANGUAGES = ("en", "de")
VALID_WAVE_TYPES = ("sine", "cosine", "square", "triangle", "sawtooth")
LANGUAGE_LABELS = {"en": "English", "de": "Deutsch"}
LABEL_TO_LANGUAGE = {v: k for k, v in LANGUAGE_LABELS.items()}

WAVE_LABELS: dict[str, dict[str, str]] = {
    "en": {
        "sine": "Sine",
        "cosine": "Cosine",
        "square": "Square",
        "triangle": "Triangle",
        "sawtooth": "Sawtooth",
    },
    "de": {
        "sine": "Sinus",
        "cosine": "Cosinus",
        "square": "Rechteck",
        "triangle": "Dreieck",
        "sawtooth": "Sägezahn",
    },
}

DEFAULT_SAMPLE_RATE = 44100
BLOCKSIZE = 4096
FLAC_METER_SCALE = 0.67
FLAC_VOL_METER_FACTOR = -1
WAV_METER_SCALE = 0.67
OGG_METER_SCALE = 0.67
ALASS2_METER_SCALE = 1.99
SMRTSTM2_METER_SCALE = 1.99
SMRTSTM4_METER_SCALE = 1.99
JSON_METER_SCALE = 1.99
DEFAULT_AUDIO_METER_SCALE = 0.67
FLAC_LOOP_FADE_SEC: float = 0.025
AUDIO_FILE_EXTENSIONS = (".flac", ".wav", ".ogg")

TRANSLATIONS: dict[str, dict[str, str]] = {
    "en": {
        "app_title": "E-Stim Player 3.0",
        "menu_file": "File",
        "menu_open_session": "Open Session...",
        "menu_create_session": "Create / Edit Session...",
        "menu_export_track": "Save Current Track as .flac...",
        "menu_export_all_tracks": "Save All Tracks as Individual .flac...",
        "menu_export_session": "Save Entire Session as .flac...",
        "menu_settings": "Settings",
        "menu_about": "Info...",
        "menu_exit": "Exit",
        "about_title": "Info – E-Stim Player",
        "about_heading": "E-Stim Player",
        "about_version": "Version {version}",
        "about_creator": "Creator: {creator}",
        "about_desc": "Desktop audio and session player for FLAC, M3U, XML, and ESSound / ALASS2 S-Expression sessions.",
        "about_btn_close": "Close",
        "btn_open_session": "Open Session",
        "btn_create_session": "New / Edit Session",
        "no_session_loaded": "No session loaded",
        "btn_start": "▶ Start",
        "btn_pause": "⏸ Pause",
        "btn_stop": "⏹ Stop",
        "loop_off": "Off",
        "loop_track": "Track",
        "loop_session": "Session",
        "tracks_label": "Tracks",
        "session_progress_label": "Session Progress:",
        "track_progress_label": "Track Progress:",
        "status_ready": "Ready",
        "status_paused": "Paused",
        "status_stopped": "Stopped",
        "status_playback_started": "Playback started",
        "status_session_finished": "Session finished",
        "status_loop_mode": "Loop mode: {mode}",
        "status_loaded": "Loaded: {filename}",
        "status_load_error": "Error loading file: {error}",
        "status_settings_saved": "Settings saved to {path}",
        "status_seeking_track": "Seeking in Track",
        "status_position_set": "Position set",
        "status_track_pos": "{prefix} {idx:02d}: {name}  ({cur:.1f}s / {dur:.1f}s){loop}",
        "status_playing_track": "Playing Track {idx:02d}: {name}  ({cur:.1f}s / {dur:.1f}s){loop}",
        "status_loop_suffix": " [Loop: {mode}]",
        "status_export_running": "FLAC export is already running...",
        "status_no_session_track": "No session loaded – track export not possible.",
        "status_no_session_batch": "No session loaded – batch export not possible.",
        "status_no_session_session": "No session loaded – session export not possible.",
        "status_exporting_single": "Exporting {label} as FLAC ({pct}%)...",
        "status_export_failed": "FLAC export failed: {error}",
        "status_export_saved": "FLAC saved: {filename} ({path})",
        "status_batch_start": "Exporting 0/{total} tracks ({pct}%) to {dir}...",
        "status_batch_progress": "Exporting {idx}/{total} ({pct}%): {filename}",
        "status_batch_failed": "Batch export failed: {error}",
        "status_batch_done": "{total} tracks saved as .flac in: {dir}",
        "status_audio_error": "Audio error on Track {idx}: {error} (sr={sr}, bs={bs}, vol={vol})",
        "export_vol_title": "FLAC Export Volume",
        "export_vol_prompt": "Export volume in % (0–200%, default: {cur_pct}%):",
        "dialog_open_title": "Open Session or FLAC",
        "filter_all_supported": "Sessions, FLAC & M3U",
        "filter_flac": "FLAC Audio",
        "filter_essound": "E-Stim Sound (.essound)",
        "filter_alass2": "E-Stim Sound (.alass2)",
        "filter_smartstim": "SmartStim4 Session",
        "filter_m3u": "M3U Playlist",
        "filter_all_files": "All Files",
        "dialog_save_track_title": "Save Track as FLAC",
        "dialog_select_base_dir": "Select Base Folder for Session Directory",
        "dialog_save_session_title": "Save Entire Session as FLAC",
        "dialog_save_alass2_title": "Save Session (.essound / .alass2)",
        "kind_playlist": "Playlist",
        "kind_tracks": "Tracks",
        "session_header": "{name}  |  {count} {kind}  |  Total: {total}",
        "detail_track_header": "Track #{index}: {name}",
        "detail_duration": "Duration: {dur:.2f} s",
        "detail_source": "Source:    {path}",
        "detail_exists": "Exists:    {ans}",
        "yes": "Yes",
        "no": "No",
        "detail_subtrack": "Subtrack {index}:",
        "detail_wave": "Wave:      {wave}",
        "detail_lfo_wave": "LFO Wave:  {wave}",
        "settings_title": "Settings – E-Stim Player",
        "settings_width": "Window Width (px):",
        "settings_height": "Window Height (px):",
        "settings_last_dir": "Last Directory:",
        "settings_icon_path": "App Icon:",
        "settings_browse": "Browse…",
        "settings_reset_icon": "Reset",
        "settings_master_vol": "Master Volume (%):",
        "settings_export_vol": "Export Volume (%):",
        "settings_language": "Language:",
        "settings_track_start": "Track Start:",
        "settings_track_start_double": "Double Click",
        "settings_track_start_single": "Single Click",
        "settings_gate_allass2_smrtstim4": "Gate TOn=0.1 / TOff=0 (.essound, .allass2, smrtstim4):",
        "settings_flac_loop_fade": "FLAC-Loop-Fade (ms):",
        "settings_flac_loop_fade": "FLAC Loop Fade (ms):",
        "settings_file_info": "File: {path}",
        "settings_btn_current_size": "Current Size",
        "settings_btn_save": "Save",
        "settings_err_min_size": "Minimum size: 400 x 300 px",
        "settings_err_vol_range": "Master volume must be between 0 and 100%.",
        "settings_err_export_vol_range": "Export volume must be between 0 and 200% (or empty).",
        "settings_err_invalid_int": "Please enter valid integer numbers.",
        "err_soundfile_missing": "The 'soundfile' package is not installed ('pip install soundfile').",
        "err_audio_not_found": "Audio file not found: {path}",
        "creator_title": "Session Creator / Editor",
        "creator_session_name": "Session Name:",
        "creator_creator": "Creator:",
        "creator_tracks": "Tracks",
        "creator_add_track": "+ Add Track",
        "creator_dup_track": "Duplicate",
        "creator_del_track": "Delete",
        "creator_track_name": "Track Name:",
        "creator_track_time": "Duration (s):",
        "creator_track_num": "Track #:",
        "creator_ch0": "Channel 0 (Left)",
        "creator_ch1": "Channel 1 (Right)",
        "creator_wave": "Carrier Wave:",
        "creator_lfo_wave": "LFO Wave:",
        "creator_apply_wave_all": "Apply Waveforms to All Tracks",
        "creator_wave_applied": "Waveforms applied to all {count} tracks.",
        "creator_bf": "Base Freq (bf, Hz):",
        "creator_vol": "Volume (vol):",
        "creator_volc": "Vol Slope (volc):",
        "creator_vol_ramp": "Ramp to Vol 100 (s):",
        "creator_ton": "Gate On (t_on, s):",
        "creator_toff": "Gate Off (t_off, s):",
        "creator_bfm_act": "BFM Active",
        "creator_bfm_mf": "BFM Mod Freq (mf):",
        "creator_bfm_md": "BFM Mod Depth (md):",
        "creator_pam_act": "PAM Active",
        "creator_pam_mf": "PAM Mod Freq (mf):",
        "creator_pam_md": "PAM Mod Depth (md):",
        "creator_save_load": "Save .essound",
        "creator_apply_only": "Load into Player",
        "creator_err_name": "Please enter a session name.",
    },
    "de": {
        "app_title": "E-Stim Player 3.0",
        "menu_file": "Datei",
        "menu_open_session": "Session öffnen...",
        "menu_create_session": "Session erstellen / bearbeiten...",
        "menu_export_track": "Aktuellen Track als .flac speichern...",
        "menu_export_all_tracks": "Alle Tracks als einzelne .flac speichern...",
        "menu_export_session": "Ganze Session als .flac speichern...",
        "menu_settings": "Einstellungen",
        "menu_about": "Info...",
        "menu_exit": "Beenden",
        "about_title": "Info – E-Stim Player",
        "about_heading": "E-Stim Player",
        "about_version": "Version {version}",
        "about_creator": "Creator: {creator}",
        "about_desc": "Desktop-Audio- und Session-Player für FLAC-, M3U-, XML- sowie ESSound- und ALASS2-S-Expression-Sessions.",
        "about_btn_close": "Schließen",
        "btn_open_session": "Session öffnen",
        "btn_create_session": "Session erstellen",
        "no_session_loaded": "Keine Session geladen",
        "btn_start": "▶ Start",
        "btn_pause": "⏸ Pause",
        "btn_stop": "⏹ Stop",
        "loop_off": "Aus",
        "loop_track": "Track",
        "loop_session": "Session",
        "tracks_label": "Tracks",
        "session_progress_label": "Session-Fortschritt:",
        "track_progress_label": "Track-Fortschritt:",
        "status_ready": "Bereit",
        "status_paused": "Pausiert",
        "status_stopped": "Gestoppt",
        "status_playback_started": "Wiedergabe gestartet",
        "status_session_finished": "Session beendet",
        "status_loop_mode": "Loop-Modus: {mode}",
        "status_loaded": "Geladen: {filename}",
        "status_load_error": "Fehler beim Laden: {error}",
        "status_settings_saved": "Einstellungen gespeichert in {path}",
        "status_seeking_track": "Spule in Track",
        "status_position_set": "Position gesetzt",
        "status_track_pos": "{prefix} {idx:02d}: {name}  ({cur:.1f}s / {dur:.1f}s){loop}",
        "status_playing_track": "Spiele Track {idx:02d}: {name}  ({cur:.1f}s / {dur:.1f}s){loop}",
        "status_loop_suffix": " [Loop: {mode}]",
        "status_export_running": "FLAC-Export läuft bereits...",
        "status_no_session_track": "Keine Session geladen – Track-Export nicht möglich.",
        "status_no_session_batch": "Keine Session geladen – Batch-Export nicht möglich.",
        "status_no_session_session": "Keine Session geladen – Session-Export nicht möglich.",
        "status_exporting_single": "Exportiere {label} als FLAC ({pct}%)...",
        "status_export_failed": "FLAC-Export fehlgeschlagen: {error}",
        "status_export_saved": "FLAC gespeichert: {filename} ({path})",
        "status_batch_start": "Exportiere 0/{total} Tracks ({pct}%) nach {dir}...",
        "status_batch_progress": "Exportiere {idx}/{total} ({pct}%): {filename}",
        "status_batch_failed": "Batch-Export fehlgeschlagen: {error}",
        "status_batch_done": "{total} Tracks als .flac gespeichert in: {dir}",
        "status_audio_error": "Audio-Fehler bei Track {idx}: {error} (sr={sr}, bs={bs}, vol={vol})",
        "export_vol_title": "FLAC-Export Lautstärke",
        "export_vol_prompt": "Export-Lautstärke in % (0–200%, Standard: {cur_pct}%):",
        "dialog_open_title": "Session oder FLAC öffnen",
        "filter_all_supported": "Sessions, FLAC & M3U",
        "filter_flac": "FLAC Audio",
        "filter_essound": "E-Stim Sound (.essound)",
        "filter_alass2": "E-Stim Sound (.alass2)",
        "filter_smartstim": "SmartStim4 Session",
        "filter_m3u": "M3U Playlist",
        "filter_all_files": "Alle Dateien",
        "dialog_save_track_title": "Track als FLAC speichern",
        "dialog_select_base_dir": "Basisordner für Session-Ordner auswählen",
        "dialog_save_session_title": "Ganze Session als FLAC speichern",
        "dialog_save_alass2_title": "Session speichern (.essound / .alass2)",
        "kind_playlist": "Playlist",
        "kind_tracks": "Tracks",
        "session_header": "{name}  |  {count} {kind}  |  Gesamt: {total}",
        "detail_track_header": "Track #{index}: {name}",
        "detail_duration": "Dauer: {dur:.2f} s",
        "detail_source": "Quelle:    {path}",
        "detail_exists": "Existiert: {ans}",
        "yes": "Ja",
        "no": "Nein",
        "detail_subtrack": "Subtrack {index}:",
        "detail_wave": "Welle:     {wave}",
        "detail_lfo_wave": "LFO-Welle: {wave}",
        "settings_title": "Einstellungen – E-Stim Player",
        "settings_width": "Fensterbreite (px):",
        "settings_height": "Fensterhöhe (px):",
        "settings_last_dir": "Letzter Ordner:",
        "settings_icon_path": "App-Icon:",
        "settings_browse": "Durchsuchen…",
        "settings_reset_icon": "Standard",
        "settings_master_vol": "Master-Volumen (%):",
        "settings_export_vol": "Export-Lautstärke (%):",
        "settings_language": "Sprache:",
        "settings_track_start": "Track-Start:",
        "settings_track_start_double": "Doppelklick",
        "settings_track_start_single": "Einfachklick",
        "settings_gate_allass2_smrtstim4": "Gate TOn=0,1 / TOff=0 (.essound, .allass2, smrtstim4):",
        "settings_file_info": "Datei: {path}",
        "settings_btn_current_size": "Aktuelle Größe",
        "settings_btn_save": "Speichern",
        "settings_err_min_size": "Mindestgröße: 400 x 300 px",
        "settings_err_vol_range": "Master-Volumen muss zwischen 0 und 100 % liegen.",
        "settings_err_export_vol_range": "Export-Lautstärke muss zwischen 0 und 200 % liegen (oder leer sein).",
        "settings_err_invalid_int": "Bitte gültige Ganzzahlen eingeben.",
        "err_soundfile_missing": "Das Paket 'soundfile' ist nicht installiert ('pip install soundfile').",
        "err_audio_not_found": "Audio-Datei nicht gefunden: {path}",
        "creator_title": "Session-Ersteller / Editor",
        "creator_session_name": "Session-Name:",
        "creator_creator": "Ersteller:",
        "creator_tracks": "Tracks",
        "creator_add_track": "+ Track hinzufügen",
        "creator_dup_track": "Duplizieren",
        "creator_del_track": "Löschen",
        "creator_track_name": "Track-Name:",
        "creator_track_time": "Dauer (s):",
        "creator_track_num": "Track-Nr.:",
        "creator_ch0": "Kanal 0 (Links)",
        "creator_ch1": "Kanal 1 (Rechts)",
        "creator_wave": "Trägerwelle:",
        "creator_lfo_wave": "LFO-Welle (BFM/PAM):",
        "creator_apply_wave_all": "Wellenformen auf alle Tracks anwenden",
        "creator_wave_applied": "Wellenformen auf alle {count} Tracks angewendet.",
        "creator_bf": "Grundfrequenz (bf, Hz):",
        "creator_vol": "Lautstärke (vol):",
        "creator_volc": "Vol-Anstieg (volc):",
        "creator_vol_ramp": "Hochlauf auf Vol 100 (s):",
        "creator_ton": "Gate An (t_on, s):",
        "creator_toff": "Gate Aus (t_off, s):",
        "creator_bfm_act": "BFM aktiv",
        "creator_bfm_mf": "BFM Mod-Freq (mf):",
        "creator_bfm_md": "BFM Mod-Hub (md):",
        "creator_pam_act": "PAM aktiv",
        "creator_pam_mf": "PAM Mod-Freq (mf):",
        "creator_pam_md": "PAM Mod-Hub (md):",
        "creator_save_load": ".essound speichern",
        "creator_apply_only": "In Player laden",
        "creator_err_name": "Bitte einen Session-Namen eingeben.",
    },
}


def _normalize_wave_type(raw: Any, default: str = "sine") -> str:
    fallback = default if default in VALID_WAVE_TYPES else "sine"
    if not isinstance(raw, str):
        return fallback
    val = raw.strip().lower()
    aliases = {
        "sin": "sine",
        "sinus": "sine",
        "cos": "cosine",
        "cosinus": "cosine",
        "rect": "square",
        "rechteck": "square",
        "tri": "triangle",
        "dreieck": "triangle",
        "saw": "sawtooth",
        "saege": "sawtooth",
        "säge": "sawtooth",
        "saegezahn": "sawtooth",
        "sägezahn": "sawtooth",
    }
    norm = aliases.get(val, val)
    return norm if norm in VALID_WAVE_TYPES else fallback


def _wave_display_values(lang: str) -> List[str]:
    table = WAVE_LABELS.get(lang, WAVE_LABELS["en"])
    return [table[w] for w in VALID_WAVE_TYPES]


def _wave_key_to_display(wave_key: str, lang: str) -> str:
    norm = _normalize_wave_type(wave_key, "sine")
    table = WAVE_LABELS.get(lang, WAVE_LABELS["en"])
    return table.get(norm, table["sine"])


def _wave_display_to_key(label: str, lang: str) -> str:
    if not isinstance(label, str):
        return "sine"
    cleaned = label.strip()
    for lang_table in WAVE_LABELS.values():
        for key, disp in lang_table.items():
            if disp.lower() == cleaned.lower():
                return key
    return _normalize_wave_type(cleaned, "sine")


def _eval_waveform(wave_type: str, phase_arr: np.ndarray) -> np.ndarray:
    """Evaluates waveform for phase_arr in radians (float64)."""
    w = _normalize_wave_type(wave_type, "sine")
    if w == "cosine":
        return np.cos(phase_arr)
    if w == "square":
        return np.where(np.sin(phase_arr) >= 0.0, 1.0, -1.0)
    if w == "triangle":
        return (2.0 / np.pi) * np.arcsin(np.sin(phase_arr))
    if w == "sawtooth":
        cycles = phase_arr / (2.0 * np.pi)
        return 2.0 * (cycles - np.floor(cycles + 0.5))
    return np.sin(phase_arr)


def _get_meter_scale_for_path(filepath: Optional[str]) -> float:
    if not filepath:
        return DEFAULT_AUDIO_METER_SCALE
    ext = os.path.splitext(filepath)[1].lower()
    if ext == ".flac":
        return FLAC_METER_SCALE
    if ext == ".wav":
        return WAV_METER_SCALE
    if ext == ".ogg":
        return OGG_METER_SCALE
    if ext in (".alass2", ".essound"):
        return ALASS2_METER_SCALE
    if ext == ".smrtstm2":
        return SMRTSTM2_METER_SCALE
    if ext == ".smrtstm4":
        return SMRTSTM4_METER_SCALE
    if ext == ".json":
        return JSON_METER_SCALE
    return DEFAULT_AUDIO_METER_SCALE


def tr_text(lang: str, key: str, **kwargs) -> str:
    table = TRANSLATIONS.get(lang, TRANSLATIONS["en"])
    template = table.get(key, TRANSLATIONS["en"].get(key, key))
    if kwargs:
        try:
            return template.format(**kwargs)
        except Exception:
            return template
    return template


def _normalize_loop_key(raw: Any, default: str = "off") -> str:
    if not isinstance(raw, str):
        return default
    val = raw.strip().lower()
    if val in ("off", "aus"):
        return "off"
    if val == "track":
        return "track"
    if val == "session":
        return "session"
    return default


def _to_float(value: Any, default: float = 0.0) -> float:
    if value is None or isinstance(value, bool):
        return float(default)
    if isinstance(value, (int, float, np.number)):
        val = float(value)
        return val if np.isfinite(val) else float(default)
    if isinstance(value, str):
        cleaned = value.strip().replace(",", ".")
        if not cleaned:
            return float(default)
        try:
            val = float(cleaned)
            return val if np.isfinite(val) else float(default)
        except ValueError:
            return float(default)
    return float(default)


def _to_int(value: Any, default: int = 0) -> int:
    return int(round(_to_float(value, float(default))))


def _to_float32_stereo(arr: Any, frames: int) -> np.ndarray:
    safe_frames = max(1, _to_int(frames, 1))
    try:
        a = np.array(arr, dtype=np.float32, copy=True)
    except Exception:
        return np.zeros((safe_frames, 2), dtype=np.float32)

    if a.size == 0:
        return np.zeros((safe_frames, 2), dtype=np.float32)
    if a.ndim == 1:
        a = np.repeat(a[:, None], 2, axis=1)
    elif a.shape[1] == 1:
        a = np.repeat(a, 2, axis=1)
    else:
        a = a[:, :2]

    if len(a) < safe_frames:
        pad = np.zeros((safe_frames - len(a), 2), dtype=np.float32)
        a = np.vstack((a, pad))
    elif len(a) > safe_frames:
        a = a[:safe_frames]

    a = np.nan_to_num(a, nan=0.0, posinf=1.0, neginf=-1.0)
    a = np.clip(a, -1.0, 1.0)
    return np.ascontiguousarray(a, dtype=np.float32)


def _apply_pan_stereo(stereo_arr: np.ndarray, pan: float) -> np.ndarray:
    """Applies stereo balance (-1.0 = left, 0.0 = center, +1.0 = right)."""
    p = max(-1.0, min(1.0, _to_float(pan, 0.0)))
    if len(stereo_arr) == 0 or abs(p) < 1e-6:
        return stereo_arr
    gain_l = 1.0 if p <= 0.0 else (1.0 - p)
    gain_r = 1.0 if p >= 0.0 else (1.0 + p)
    out = np.array(stereo_arr, dtype=np.float32, copy=True)
    out[:, 0] = np.clip(out[:, 0] * float(gain_l), -1.0, 1.0)
    out[:, 1] = np.clip(out[:, 1] * float(gain_r), -1.0, 1.0)
    return np.ascontiguousarray(out, dtype=np.float32)


def _apply_export_gain(stereo_arr: np.ndarray, gain: float) -> np.ndarray:
    """Applies an export gain factor to a stereo array with safe clipping."""
    g = max(0.0, _to_float(gain, 1.0))
    safe_len = max(1, len(stereo_arr))
    if len(stereo_arr) == 0 or abs(g - 1.0) < 1e-6:
        return _to_float32_stereo(stereo_arr, safe_len)
    out = np.array(stereo_arr, dtype=np.float32, copy=True) * np.float32(g)
    out = np.nan_to_num(out, nan=0.0, posinf=1.0, neginf=-1.0)
    out = np.clip(out, -1.0, 1.0)
    return np.ascontiguousarray(out, dtype=np.float32)


def _compute_channel_vol_pct(st: Optional[SubtrackConfig], elapsed_sec: float) -> float:
    if st is None:
        return 0.0
    t = max(0.0, _to_float(elapsed_sec, 0.0))
    st_vol = _to_float(st.vol, 0.0)
    vol_start_pct = st_vol * 100.0 if 0.0 < st_vol <= 1.0 else st_vol
    vol_start_pct = max(0.0, min(100.0, vol_start_pct))
    st_vol_c = _to_float(st.vol_c, 0.0)
    ramp_sec = max(0.0, _to_float(st.vol_ramp_sec, 0.0))
    if abs(st_vol_c) > 1e-9:
        cur_pct = vol_start_pct + st_vol_c * t
    elif ramp_sec > 0.0:
        prog = max(0.0, min(1.0, t / ramp_sec))
        cur_pct = vol_start_pct + (100.0 - vol_start_pct) * prog
    else:
        cur_pct = vol_start_pct
    return max(0.0, min(100.0, cur_pct))

def _format_pan_label(pan: float) -> str:
    p = max(-1.0, min(1.0, _to_float(pan, 0.0)))
    pct = int(round(abs(p) * 100))
    if pct == 0:
        return "L/R: 0"
    if p < 0:
        return f"L: {pct}%"
    return f"R: {pct}%"


def _format_mm_ss(seconds: float) -> str:
    total_sec = max(0, int(round(_to_float(seconds, 0.0))))
    mins, secs = divmod(total_sec, 60)
    return f"{mins}:{secs:02d}"


def parse_german_float(value: Optional[str], default: float = 0.0) -> float:
    if value is None or str(value).strip() == "":
        return float(default)
    return _to_float(value, default)


def parse_bool(value: Optional[str], default: bool = False) -> bool:
    if value is None:
        return default
    if isinstance(value, bool):
        return value
    return str(value).strip().lower() in ("true", "1", "yes", "t")


def sanitize_filename(name: str) -> str:
    cleaned = "".join(ch if ch.isalnum() or ch in (" ", "-", "_") else "_" for ch in name).strip()
    return cleaned or "export"


def get_session_export_dir(base_dir: str, session_name: str) -> str:
    root_dir = base_dir if os.path.isdir(base_dir) else os.path.expanduser("~")
    folder_name = sanitize_filename(session_name)
    session_dir = os.path.join(root_dir, folder_name)
    os.makedirs(session_dir, exist_ok=True)
    return session_dir


def get_settings_path() -> str:
    config_dir = os.path.join(os.path.expanduser("~"), ".config", "E-Stim")
    os.makedirs(config_dir, exist_ok=True)
    return os.path.join(config_dir, "settings.json")


def load_settings(
    default_width: int = 900,
    default_height: int = 620,
    default_vol: float = 0.7,
    default_loop_mode: str = "off",
    default_last_session: Optional[str] = None,
    default_last_track_idx: int = 0,
    default_pan: float = 0.0,
    default_language: str = "en",
    default_export_vol_pct: Optional[int] = None,
    default_creator_width: int = 860,
    default_creator_height: int = 620,
    default_start_on_double_click: bool = True,
    default_icon_path: str = "",
) -> dict:
    norm_default_loop = _normalize_loop_key(default_loop_mode, "off")
    norm_default_lang = default_language if default_language in VALID_LANGUAGES else "en"
    c_w_def = max(740, _to_int(default_creator_width, 860))
    c_h_def = max(520, _to_int(default_creator_height, 620))
    double_click_def = bool(default_start_on_double_click)
    icon_def = str(default_icon_path or "").strip()
    fallback = {
        "window_width": default_width,
        "window_height": default_height,
        "last_dir": os.path.expanduser("~"),
        "master_vol": default_vol,
        "pan": max(-1.0, min(1.0, _to_float(default_pan, 0.0))),
        "loop_mode": norm_default_loop,
        "last_session": default_last_session,
        "last_track_idx": 0,
        "language": norm_default_lang,
        "export_vol_pct": default_export_vol_pct,
        "creator_width": c_w_def,
        "creator_height": c_h_def,
        "settings_width": 680,
        "settings_height": 465,
        "start_on_double_click": double_click_def,
        "gate_allass2_smrtstim4": False,
        "icon_path": icon_def,
    }
    path = get_settings_path()
    if not os.path.exists(path):
        _ret = fallback
        if isinstance(_ret, dict):
            _fade = _ret.get("flac_loop_fade_sec")
            _fade_sec = set_flac_loop_fade_sec(FLAC_LOOP_FADE_SEC if _fade is None else _fade)
            _ret["flac_loop_fade_sec"] = _fade_sec
        return _ret
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        w = _to_int(data.get("window_width", default_width), default_width)
        h = _to_int(data.get("window_height", default_height), default_height)
        if w < 400 or h < 300:
            w, h = default_width, default_height
        c_w = _to_int(data.get("creator_width", c_w_def), c_w_def)
        c_h = _to_int(data.get("creator_height", c_h_def), c_h_def)
        if c_w < 740 or c_h < 520:
            c_w, c_h = c_w_def, c_h_def
        s_w = max(560, _to_int(data.get("settings_width", 680), 680))
        s_h = max(440, _to_int(data.get("settings_height", 465), 465))
        last_dir = data.get("last_dir") or os.path.expanduser("~")
        if not os.path.isdir(last_dir):
            last_dir = os.path.expanduser("~")
        vol = _to_float(data.get("master_vol", default_vol), default_vol)
        vol = max(0.0, min(1.0, vol))
        pan = max(-1.0, min(1.0, _to_float(data.get("pan", default_pan), default_pan)))
        loop_mode = _normalize_loop_key(data.get("loop_mode", norm_default_loop), norm_default_loop)
        raw_lang = str(data.get("language", norm_default_lang)).strip().lower()
        language = raw_lang if raw_lang in VALID_LANGUAGES else norm_default_lang
        raw_session = data.get("last_session", default_last_session)
        last_session: Optional[str] = None
        if isinstance(raw_session, str) and raw_session.strip():
            abs_sess = os.path.abspath(raw_session.strip())
            if os.path.isfile(abs_sess):
                last_session = abs_sess
        raw_exp_pct = data.get("export_vol_pct", default_export_vol_pct)
        export_vol_pct: Optional[int] = None
        if raw_exp_pct is not None and not isinstance(raw_exp_pct, bool):
            export_vol_pct = max(0, min(200, _to_int(raw_exp_pct, 70)))
        start_on_double_click = parse_bool(data.get("start_on_double_click"), double_click_def)
        gate_allass2_smrtstim4 = parse_bool(data.get("gate_allass2_smrtstim4"), False)
        icon_path = str(data.get("icon_path") or icon_def).strip()
        raw_fade = data.get("flac_loop_fade_sec", FLAC_LOOP_FADE_SEC)
        flac_loop_fade_sec = set_flac_loop_fade_sec(FLAC_LOOP_FADE_SEC if raw_fade is None else raw_fade)
        _ret = {
            "window_width": w,
            "window_height": h,
            "last_dir": last_dir,
            "master_vol": vol,
            "pan": pan,
            "loop_mode": loop_mode,
            "last_session": last_session,
            "last_track_idx": 0,
            "language": language,
            "export_vol_pct": export_vol_pct,
            "creator_width": c_w,
            "creator_height": c_h,
            "settings_width": s_w,
            "settings_height": s_h,
            "start_on_double_click": start_on_double_click,
            "gate_allass2_smrtstim4": gate_allass2_smrtstim4,
            "icon_path": icon_path,
            "flac_loop_fade_sec": flac_loop_fade_sec,
        }
        if isinstance(_ret, dict):
            _fade = _ret.get("flac_loop_fade_sec")
            _fade_sec = set_flac_loop_fade_sec(FLAC_LOOP_FADE_SEC if _fade is None else _fade)
            _ret["flac_loop_fade_sec"] = _fade_sec
        return _ret
    except Exception:
        _ret = fallback
        if isinstance(_ret, dict):
            _fade = _ret.get("flac_loop_fade_sec")
            _fade_sec = set_flac_loop_fade_sec(FLAC_LOOP_FADE_SEC if _fade is None else _fade)
            _ret["flac_loop_fade_sec"] = _fade_sec
        return _ret



def set_flac_loop_fade_sec(value: object) -> float:
    global FLAC_LOOP_FADE_SEC
    to_float_fn = globals().get("_to_float")
    if callable(to_float_fn):
        val = max(0.0, min(1.0, to_float_fn(value, 0.025)))
    else:
        try:
            val = max(0.0, min(1.0, float(value)))
        except (TypeError, ValueError):
            val = 0.025
    FLAC_LOOP_FADE_SEC = val
    return val
def save_settings(
    width: int,
    height: int,
    last_dir: str,
    master_vol: float,
    loop_mode: str = "off",
    last_session: Optional[str] = None,
    last_track_idx: int = 0,
    pan: float = 0.0,
    language: str = "en",
    export_vol_pct: Optional[int] = None,
    creator_width: int = 860,
    creator_height: int = 620,
    settings_width: int = 680,
    settings_height: int = 465,
    start_on_double_click: bool = True,
    gate_allass2_smrtstim4: bool = False,
    icon_path: str = "",
) -> str:
    path = get_settings_path()
    import traceback
    valid_mode = _normalize_loop_key(loop_mode, "off")
    valid_lang = language if language in VALID_LANGUAGES else "en"
    session_val = os.path.abspath(last_session) if last_session else None
    safe_vol = max(0.0, min(1.0, _to_float(master_vol, 0.7)))
    safe_pan = max(-1.0, min(1.0, _to_float(pan, 0.0)))
    safe_cw = max(740, _to_int(creator_width, 860))
    safe_ch = max(520, _to_int(creator_height, 620))
    exp_pct_val: Optional[int] = (
        max(0, min(200, _to_int(export_vol_pct, 70)))
        if (export_vol_pct is not None and not isinstance(export_vol_pct, bool))
        else None
    )
    safe_sw = max(560, _to_int(settings_width, 680))
    safe_sh = max(440, _to_int(settings_height, 465))

    payload = {
        "window_width": _to_int(width, 900),
        "window_height": _to_int(height, 620),
        "last_dir": str(last_dir),
        "master_vol": round(safe_vol, 4),
        "pan": round(safe_pan, 4),
        "loop_mode": valid_mode,
        "last_session": session_val,
        "last_track_idx": max(0, _to_int(last_track_idx, 0)),
        "language": valid_lang,
        "export_vol_pct": exp_pct_val,
        "creator_width": safe_cw,
        "creator_height": safe_ch,
        "settings_width": safe_sw,
        "settings_height": safe_sh,
        "start_on_double_click": bool(start_on_double_click),
        "gate_allass2_smrtstim4": bool(gate_allass2_smrtstim4),
        "icon_path": str(icon_path or "").strip(),
    }
    payload["flac_loop_fade_sec"] = set_flac_loop_fade_sec(FLAC_LOOP_FADE_SEC)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)
    return path
@dataclass
class SubtrackConfig:
    index: int
    bf: Optional[float] = None
    vol: float = 0.0
    vol_c: float = 0.0
    vol_ramp_sec: float = 0.0
    t_on: Optional[float] = None
    t_off: Optional[float] = None
    t_att: float = 0.0
    sine_mix: float = 0.0
    vol_cap_pct: float = 100.0
    wave_type: str = "sine"
    lfo_wave_type: str = "sine"
    bfm_act: bool = False
    bfm_mf: float = 0.0
    bfm_md: float = 0.0
    pam_act: bool = False
    pam_mf: float = 0.0
    pam_md: float = 0.0


def _parse_smrtstim4_sine_mix(pattern_type: Optional[str]) -> float:
    if not pattern_type:
        return 0.0
    m = re.search(r"sinesquare\s*(\d+)", str(pattern_type), re.IGNORECASE)
    if not m:
        return 0.0
    pct = int(m.group(1))
    pct = max(0, min(90, int(round(pct / 10.0) * 10)))
    return round(pct / 100.0, 2)


@dataclass
class TrackConfig:
    index: int
    name: str
    duration: float
    subtracks: List[SubtrackConfig] = field(default_factory=list)
    audio_path: Optional[str] = None


def _mix_sine_square_signal(sine_sig, square_sig, sine_mix: float):
    mix = max(0.0, min(0.9, float(sine_mix or 0.0)))
    if mix <= 0.0:
        return square_sig
    return (mix * sine_sig) + ((1.0 - mix) * square_sig)


def _resolve_allass2_smrtstim4_gate(gate_enabled: bool, t_on, t_off, *hints) -> tuple:
    if gate_enabled and (t_on is None or t_off is None):
        blob = ' '.join(str(h or '') for h in hints).lower()
        if 'essound' in blob or 'alass2' in blob or 'allass2' in blob or 'smrtstim4' in blob:
            return (
                0.1 if t_on is None else t_on,
                0.0 if t_off is None else t_off,
            )
    return t_on, t_off


@dataclass
class SessionConfig:
    name: str
    channels: int
    tracks: List[TrackConfig]
    is_playlist: bool = False
    creator: str = "SmartStim"
    creation: str = ""
    modification: str = ""
    meter_scale: float = DEFAULT_AUDIO_METER_SCALE
    source_path: Optional[str] = None
    format_name: Optional[str] = None


def _fmt_num(val: float) -> str:
    if abs(val - round(val)) < 1e-9:
        return str(int(round(val)))
    return f"{val:.6f}".rstrip("0").rstrip(".")


def _escape_sexp_str(text: str) -> str:
    return text.replace("\\", "\\\\").replace('"', '\\"')


def format_sexp_session(session: SessionConfig) -> str:
    """Serializes a SessionConfig into S-Expression format (:Session_name, :Track_name, :CHANNELS ...)."""
    now_str = datetime.datetime.now().strftime("%d/%m/%Y %I:%M:%S %p")
    creator_str = session.creator.strip() or "SmartStim"
    creation_str = session.creation.strip() or now_str
    mod_str = now_str

    header = (
        f'(:Session_name "{_escape_sexp_str(session.name)}" '
        f':Creator "{_escape_sexp_str(creator_str)}" '
        f':Creation "{_escape_sexp_str(creation_str)}" '
        f':Modification "{_escape_sexp_str(mod_str)}" )'
    )
    parts: List[str] = [header]

    for pos, tr in enumerate(session.tracks):
        t_num = _to_int(tr.index, pos + 1)
        t_dur = max(0.05, _to_float(tr.duration, 1.0))
        ch_blocks: List[str] = []
        sub_list = tr.subtracks if tr.subtracks else [
            SubtrackConfig(index=0, bf=280.0, vol=0.8, wave_type="sine", lfo_wave_type="sine"),
            SubtrackConfig(index=1, bf=280.0, vol=0.8, wave_type="sine", lfo_wave_type="sine"),
        ]
        for s_pos, st in enumerate(sub_list):
            ch_idx = _to_int(st.index, s_pos)
            wave_key = _normalize_wave_type(getattr(st, "wave_type", "sine"), "sine")
            lfo_wave_key = _normalize_wave_type(getattr(st, "lfo_wave_type", "sine"), "sine")
            lines = [f"(:CHANNEL {ch_idx}"]
            lines.append(f"  :wave {wave_key}")
            lines.append(f"  :lfo_wave {lfo_wave_key}")
            if st.bf is not None:
                lines.append(f"  :bf {_fmt_num(_to_float(st.bf, 0.0))}")
            raw_vol = _to_float(st.vol, 0.0)
            vol_sexp = raw_vol * 100.0 if 0.0 < raw_vol <= 1.0 else raw_vol
            lines.append(f"  :vol {_fmt_num(vol_sexp)}")
            if abs(_to_float(st.vol_c, 0.0)) > 1e-9:
                lines.append(f"  :volc {_fmt_num(_to_float(st.vol_c, 0.0))}")
            if _to_float(st.vol_ramp_sec, 0.0) > 0.0:
                lines.append(f"  :vol_ramp {_fmt_num(_to_float(st.vol_ramp_sec, 0.0))}")
            ton_val = _to_float(st.t_on, 0.0) if st.t_on is not None else 0.0
            toff_val = _to_float(st.t_off, 0.0) if st.t_off is not None else 0.0
            if st.t_on is not None and ton_val > 0.0:
                lines.append(f"  :t_on {_fmt_num(ton_val)}")
            if st.t_off is not None and (toff_val > 0.0 or (st.t_on is not None and ton_val > 0.0)):
                lines.append(f"  :t_off {_fmt_num(toff_val)}")
            _sm_val = round(max(0.0, min(0.9, _to_float(getattr(st, "sine_mix", 0.0), 0.0))) * 10) / 10.0
            if _sm_val > 0.0:
                lines.append(f"  :sine_mix {_fmt_num(_sm_val)}")
            if abs(_to_float(st.t_att, 0.0)) > 1e-9:
                lines.append(f"  :t_att {_fmt_num(_to_float(st.t_att, 0.0))}")
            _cap_pct = _normalize_vol_cap_pct(getattr(st, "vol_cap_pct", 100.0))
            if abs(_cap_pct - 100.0) > 1e-9:
                lines.append(f"  :vol_cap_pct {_fmt_num(_cap_pct)}")
            if st.bfm_act:
                lines.append(
                    f"  :bfm_act T  :bfm_mf {_fmt_num(_to_float(st.bfm_mf, 0.0))} "
                    f":bfm_md {_fmt_num(_to_float(st.bfm_md, 0.0))}"
                )
            if st.pam_act:
                lines.append(
                    f"  :pam_act T  :pam_mf {_fmt_num(_to_float(st.pam_mf, 0.0))} "
                    f":pam_md {_fmt_num(_to_float(st.pam_md, 0.0))}"
                )
            lines.append(")")
            ch_blocks.append("\n".join(lines))

        track_block = (
            f'(:Track_name "{_escape_sexp_str(tr.name)}"  '
            f':Track_time {_fmt_num(t_dur)}  '
            f':Track_number {t_num}  :CHANNELS\n'
            f'(({chr(10).join(ch_blocks)}\n)))'
        )
        parts.append(track_block)

    return "\n".join(parts) + "\n"


def save_sexp_session(filepath: str, session: SessionConfig) -> str:
    abs_fp = os.path.abspath(filepath)
    if not os.path.splitext(abs_fp)[1]:
        abs_fp += ".essound"
    os.makedirs(os.path.dirname(abs_fp), exist_ok=True)
    content = format_sexp_session(session)
    with open(abs_fp, "w", encoding="utf-8") as f:
        f.write(content)
    return abs_fp


def probe_audio_duration(filepath: str) -> float:
    if not os.path.isfile(filepath):
        return 0.05
    if sf is not None:
        try:
            info = sf.info(filepath)
            if info.samplerate and info.samplerate > 0:
                return max(0.05, float(info.frames) / float(info.samplerate))
        except Exception:
            pass
    return 0.05


def load_single_audio_file(filepath: str) -> SessionConfig:
    """Loads a single audio file (e.g. .flac) as a one-track session."""
    abs_fp = os.path.abspath(filepath)
    title = os.path.splitext(os.path.basename(abs_fp))[0] or "Audio"
    duration = probe_audio_duration(abs_fp)
    channels = 2
    if sf is not None:
        try:
            info = sf.info(abs_fp)
            if info.channels and info.channels > 0:
                channels = min(2, int(info.channels))
        except Exception:
            pass

    track = TrackConfig(
        index=0,
        name=title,
        duration=max(0.05, _to_float(duration, 0.05)),
        subtracks=[],
        audio_path=abs_fp,
    )
    return SessionConfig(
        name=title,
        channels=max(1, channels),
        tracks=[track],
        is_playlist=False,
        meter_scale=_get_meter_scale_for_path(abs_fp),
    )


def load_session_xml(filepath: str) -> SessionConfig:
    tree = ET.parse(filepath)
    root = tree.getroot()

    session_name = root.attrib.get("Name", os.path.basename(filepath))
    channels = _to_int(root.attrib.get("Channels", "2"), 2)
    tracks: List[TrackConfig] = []

    tracks_elem = root.find("Tracks")
    if tracks_elem is not None:
        for t_elem in tracks_elem.findall("Track"):
            t_name = t_elem.attrib.get("Name", "Untitled")
            t_time = parse_german_float(t_elem.attrib.get("Time"), 1.0)
            t_index = _to_int(t_elem.attrib.get("Index", len(tracks)), len(tracks))

            subtracks: List[SubtrackConfig] = []
            subtracks_elem = t_elem.find("Subtracks")
            if subtracks_elem is not None:
                for s_elem in subtracks_elem.findall("Subtrack"):
                    s_idx = _to_int(s_elem.attrib.get("Index", len(subtracks)), len(subtracks))

                    def get_tag(tag_name: str) -> Optional[str]:
                        el = s_elem.find(tag_name)
                        return el.attrib.get("V") if el is not None else None

                    bf_raw = get_tag("BF")
                    bf_val = parse_german_float(bf_raw) if bf_raw is not None else None

                    ton_raw = get_tag("TOn")
                    ton_val = parse_german_float(ton_raw) if ton_raw is not None else None

                    toff_raw = get_tag("TOff")
                    toff_val = parse_german_float(toff_raw) if toff_raw is not None else None

                    wave_val = _normalize_wave_type(get_tag("Wave"), "sine")
                    lfo_wave_val = _normalize_wave_type(get_tag("LFOWave"), wave_val)

                    # --- SMRTSTIM4_SINESQUARE_MIX_START ---
                    _bf_pat = s_elem.find("BF_Pattern") if s_elem is not None else None
                    _sine_mix = _parse_smrtstim4_sine_mix(_bf_pat.attrib.get("Type") if _bf_pat is not None else None)
                    # --- SMRTSTIM4_SINESQUARE_MIX_END ---
                    _vol_cap_raw = (
                        get_tag("VolCapPct")
                        or get_tag("VolCap")
                        or get_tag("MaxVol")
                        or s_elem.attrib.get("VolCapPct")
                        or s_elem.attrib.get("vol_cap_pct")
                    )
                    if _vol_cap_raw is None:
                        _vol_cap_pct = 100.0
                    else:
                        _cap_num = parse_german_float(_vol_cap_raw, 100.0) if isinstance(_vol_cap_raw, str) else _vol_cap_raw
                        _coerce = globals().get("_coerce_loaded_vol_cap_pct") or _normalize_vol_cap_pct
                        _vol_cap_pct = _coerce(_cap_num)
                    subtracks.append(
                        SubtrackConfig(
                            index=s_idx,
                            bf=bf_val,
                            vol=(0.0 if get_tag("Vol") is None else max(0.0, min(1.0, ((lambda v: v / 100.0 if v > 1.0 else v)(parse_german_float(get_tag("Vol"), 0.0)))))),
                            vol_c=parse_german_float(get_tag("VolC"), 0.0),
                            vol_ramp_sec=max(0.0, parse_german_float(get_tag("VolRamp"), 0.0)),
                            t_on=ton_val,
                            t_off=toff_val,
                            t_att=parse_german_float(get_tag("TAtt"), 0.0),
                            sine_mix=_sine_mix,
                            wave_type=wave_val,
                            lfo_wave_type=lfo_wave_val,
                            bfm_act=parse_bool(get_tag("BFM_Act"), False),
                            bfm_mf=parse_german_float(get_tag("BFM_MF"), 0.0),
                            bfm_md=parse_german_float(get_tag("BFM_MD"), 0.0),
                            pam_act=parse_bool(get_tag("PAM_Act"), False),
                            pam_mf=parse_german_float(get_tag("PAM_MF"), 0.0),
                            pam_md=parse_german_float(get_tag("PAM_MD"), 0.0),
                            vol_cap_pct=_vol_cap_pct,
                        )
                    )

            tracks.append(
                TrackConfig(
                    index=t_index,
                    name=t_name,
                    duration=max(0.05, t_time),
                    subtracks=subtracks,
                )
            )

    ext_lower = os.path.splitext(filepath)[1].lower()
    meter_scale = SMRTSTM4_METER_SCALE if ext_lower == ".smrtstm4" else _get_meter_scale_for_path(filepath)

    for tr in tracks:
        for st in tr.subtracks:
            if 0.0 < abs(st.vol_c) < 0.05:
                st.vol_c = round(st.vol_c * 100.0, 6)

    _sess = SessionConfig(
        name=session_name,
        channels=max(1, channels),
        tracks=tracks,
        is_playlist=False,
        meter_scale=meter_scale,
        source_path=filepath,
        format_name="essound" if ext_lower == ".essound" else ("alass2" if ext_lower == ".alass2" else ext_lower.lstrip(".")),
    )
    _sess.source_path = filepath
    _sess.format_name = "allass2"
    return _sess

_SEXP_TOKEN_RE = re.compile(r'\s*(;[^\n]*|[\(\)]|:[A-Za-z0-9_]+|"(?:\\.|[^"\\])*"|[^\s\(\)]+)\s*')


def _tokenize_sexp(text: str) -> List[str]:
    tokens: List[str] = []
    pos = 0
    n = len(text)
    while pos < n:
        m = _SEXP_TOKEN_RE.match(text, pos)
        if not m:
            pos += 1
            continue
        tok = m.group(1)
        pos = m.end()
        if tok.startswith(";"):
            continue
        tokens.append(tok)
    return tokens


def _parse_sexp_forms(tokens: List[str]) -> List[Any]:
    idx = 0
    n = len(tokens)

    def _parse_one() -> Any:
        nonlocal idx
        if idx >= n:
            return None
        tok = tokens[idx]
        if tok == "(":
            idx += 1
            items: List[Any] = []
            while idx < n and tokens[idx] != ")":
                items.append(_parse_one())
            if idx < n and tokens[idx] == ")":
                idx += 1
            return items
        if tok == ")":
            idx += 1
            return None
        idx += 1
        if tok.startswith('"') and tok.endswith('"') and len(tok) >= 2:
            inner = tok[1:-1]
            try:
                return bytes(inner, "utf-8").decode("unicode_escape")
            except Exception:
                return inner.replace('\\"', '"').replace("\\\\", "\\")
        if tok.startswith(":"):
            return tok.lower()
        return tok

    forms: List[Any] = []
    while idx < n:
        val = _parse_one()
        if val is not None:
            forms.append(val)
    return forms


def _plist_to_dict(items: List[Any]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    i = 0
    while i < len(items):
        key = items[i]
        if isinstance(key, str) and key.startswith(":"):
            if i + 1 < len(items) and not (isinstance(items[i + 1], str) and items[i + 1].startswith(":")):
                out[key] = items[i + 1]
                i += 2
            else:
                out[key] = True
                i += 1
        else:
            i += 1
    return out


def load_sexp_session(filepath: str) -> SessionConfig:
    """Loads an S-Expression session (.essound / .alass2 / :Session_name, :Track_name, :CHANNELS, :CHANNEL ...)."""
    with open(filepath, "r", encoding="utf-8-sig", errors="replace") as f:
        raw_text = f.read()

    forms = _parse_sexp_forms(_tokenize_sexp(raw_text))
    session_name = os.path.basename(filepath)
    creator = "SmartStim"
    creation = ""
    modification = ""
    tracks: List[TrackConfig] = []
    max_channels = 2

    for form in forms:
        if not isinstance(form, list) or not form:
            continue
        plist = _plist_to_dict(form)

        if ":session_name" in plist:
            session_name = str(plist[":session_name"])
            if ":creator" in plist:
                creator = str(plist[":creator"])
            if ":creation" in plist:
                creation = str(plist[":creation"])
            if ":modification" in plist:
                modification = str(plist[":modification"])
            continue

        if ":track_name" in plist or ":channels" in plist or ":track_time" in plist:
            t_name = str(plist.get(":track_name", f"Track {len(tracks)}"))
            t_time = _to_float(plist.get(":track_time", 1.0), 1.0)
            t_index = _to_int(plist.get(":track_number", len(tracks)), len(tracks))

            subtracks: List[SubtrackConfig] = []
            ch_list = plist.get(":channels")
            if isinstance(ch_list, list):
                if (
                    len(ch_list) == 1
                    and isinstance(ch_list[0], list)
                    and ch_list[0]
                    and isinstance(ch_list[0][0], list)
                ):
                    channel_forms = ch_list[0]
                else:
                    channel_forms = ch_list

                for s_pos, ch_form in enumerate(channel_forms):
                    if not isinstance(ch_form, list):
                        continue
                    ch_plist = _plist_to_dict(ch_form)
                    s_idx = _to_int(ch_plist.get(":channel", s_pos), s_pos)

                    bf_raw = ch_plist.get(":bf")
                    bf_val = _to_float(bf_raw, 0.0) if bf_raw is not None else None

                    ton_raw = ch_plist.get(":t_on")
                    ton_val = _to_float(ton_raw, 0.0) if ton_raw is not None else None

                    toff_raw = ch_plist.get(":t_off")
                    toff_val = _to_float(toff_raw, 0.0) if toff_raw is not None else None

                    vol_c_val = _to_float(ch_plist.get(":volc", 0.0), 0.0)
                    if ":vol" in ch_plist:
                        vol_val = _to_float(ch_plist.get(":vol"), 0.0)
                    elif vol_c_val != 0.0:
                        vol_val = 0.5
                    else:
                        vol_val = 0.0

                    wave_raw = ch_plist.get(":wave", ch_plist.get(":waveform", "sine"))
                    wave_val = _normalize_wave_type(wave_raw, "sine")
                    lfo_wave_raw = ch_plist.get(":lfo_wave", ch_plist.get(":lfo_waveform", wave_val))
                    lfo_wave_val = _normalize_wave_type(lfo_wave_raw, wave_val)

                    subtracks.append(
                        SubtrackConfig(
                            index=s_idx,
                            bf=bf_val,
                            vol=vol_val,
                            vol_c=vol_c_val,
                            vol_ramp_sec=max(0.0, _to_float(ch_plist.get(":vol_ramp", 0.0), 0.0)),
                            t_on=ton_val,
                            t_off=toff_val,
                            t_att=_to_float(ch_plist.get(":t_att", 0.0), 0.0),
                            vol_cap_pct=_coerce_loaded_vol_cap_pct(ch_plist.get(":vol_cap_pct", ch_plist.get(":vol-cap-pct", 100.0))),
                            sine_mix=max(0.0, min(0.9, _to_float(ch_plist.get(":sine_mix", ch_plist.get(":sine-mix", 0.0)), 0.0))),
                            wave_type=wave_val,
                            lfo_wave_type=lfo_wave_val,
                            bfm_act=parse_bool(ch_plist.get(":bfm_act", False), False),
                            bfm_mf=_to_float(ch_plist.get(":bfm_mf", 0.0), 0.0),
                            bfm_md=_to_float(ch_plist.get(":bfm_md", 0.0), 0.0),
                            pam_act=parse_bool(ch_plist.get(":pam_act", False), False),
                            pam_mf=_to_float(ch_plist.get(":pam_mf", 0.0), 0.0),
                            pam_md=_to_float(ch_plist.get(":pam_md", 0.0), 0.0),
                        )
                    )

            if subtracks:
                max_channels = max(max_channels, len(subtracks))

            tracks.append(
                TrackConfig(
                    index=t_index,
                    name=t_name,
                    duration=max(0.05, t_time),
                    subtracks=subtracks,
                )
            )

    ext_lower = os.path.splitext(filepath)[1].lower()
    meter_scale = ALASS2_METER_SCALE if ext_lower in (".alass2", ".essound") else _get_meter_scale_for_path(filepath)

    sess = SessionConfig(
        name=session_name,
        channels=max_channels,
        tracks=tracks,
        is_playlist=False,
        creator=creator,
        creation=creation,
        modification=modification,
        meter_scale=meter_scale,
    )
    sess.source_path = filepath
    sess.format_name = (
        "essound"
        if ext_lower == ".essound"
        else ("alass2" if ext_lower == ".alass2" else ext_lower.lstrip("."))
    )
    return sess



def _subtrack_to_dict(st: SubtrackConfig) -> dict[str, Any]:
    _sine_mix = round(max(0.0, min(0.9, _to_float(getattr(st, "sine_mix", 0.0), 0.0))) * 10) / 10.0
    return {
        "index": _to_int(st.index, 0),
        "bf": _to_float(st.bf, 0.0) if st.bf is not None else None,
        "vol": _to_float(st.vol, 0.0),
        "vol_c": _to_float(st.vol_c, 0.0),
        "vol_ramp_sec": max(0.0, _to_float(st.vol_ramp_sec, 0.0)),
        "t_on": _to_float(st.t_on, 0.0) if st.t_on is not None else None,
        "t_off": _to_float(st.t_off, 0.0) if st.t_off is not None else None,
        "t_att": _to_float(st.t_att, 0.0),
        "vol_cap_pct": _normalize_vol_cap_pct(getattr(st, "vol_cap_pct", 100.0)),
        "sine_mix": _sine_mix,
        "wave_type": _normalize_wave_type(getattr(st, "wave_type", "sine"), "sine"),
        "lfo_wave_type": _normalize_wave_type(getattr(st, "lfo_wave_type", "sine"), "sine"),
        "bfm_act": bool(st.bfm_act),
        "bfm_mf": _to_float(st.bfm_mf, 0.0),
        "bfm_md": _to_float(st.bfm_md, 0.0),
        "pam_act": bool(st.pam_act),
        "pam_mf": _to_float(st.pam_mf, 0.0),
        "pam_md": _to_float(st.pam_md, 0.0),
    }


def _coerce_loaded_vol_cap_pct(val) -> float:
    pct = _normalize_vol_cap_pct(val)
    # Nur rohe Ratio-Zahlen (ohne '%') aus Alt-Dateien anheben: 1.0 -> 100.0, 0.8 -> 80.0
    if isinstance(val, (int, float)) and not isinstance(val, bool):
        if 0.0 < float(val) <= 1.0:
            return 100.0 if float(val) == 1.0 else round(float(val) * 100.0, 4)
    return pct

def _subtrack_from_json_dict(raw_st: dict[str, Any], fallback_idx: int) -> SubtrackConfig:
    bf_raw = raw_st.get("bf", raw_st.get("BF"))
    ton_raw = raw_st.get("t_on", raw_st.get("TOn"))
    toff_raw = raw_st.get("t_off", raw_st.get("TOff"))
    vol_raw = _to_float(raw_st.get("vol", raw_st.get("Vol", 0.0)), 0.0)
    vol_norm = max(0.0, min(1.0, vol_raw / 100.0 if vol_raw > 1.0 else vol_raw))
    wave_val = _normalize_wave_type(raw_st.get("wave_type", raw_st.get("wave", raw_st.get("Wave", "sine"))), "sine")
    lfo_val = _normalize_wave_type(
        raw_st.get("lfo_wave_type", raw_st.get("lfo_wave", raw_st.get("LFOWave", wave_val))),
        wave_val,
    )
    return SubtrackConfig(
        index=_to_int(raw_st.get("index", raw_st.get("Index", fallback_idx)), fallback_idx),
        bf=_to_float(bf_raw, 0.0) if bf_raw is not None else None,
        vol=vol_norm,
        vol_c=_to_float(raw_st.get("vol_c", raw_st.get("volc", raw_st.get("VolC", 0.0))), 0.0),
        vol_ramp_sec=max(0.0, _to_float(raw_st.get("vol_ramp_sec", raw_st.get("vol_ramp", raw_st.get("VolRamp", 0.0))), 0.0)),
        t_on=_to_float(ton_raw, 0.0) if ton_raw is not None else None,
        t_off=_to_float(toff_raw, 0.0) if toff_raw is not None else None,
        t_att=_to_float(raw_st.get("t_att", raw_st.get("TAtt", 0.0)), 0.0),
        vol_cap_pct=_coerce_loaded_vol_cap_pct(raw_st.get("vol_cap_pct", raw_st.get("vol_cap", 100.0))),
        sine_mix=max(0.0, min(0.9, _to_float(raw_st.get("sine_mix", 0.0), 0.0))),
        wave_type=wave_val,
        lfo_wave_type=lfo_val,
        bfm_act=parse_bool(raw_st.get("bfm_act", raw_st.get("BFM_Act", False)), False),
        bfm_mf=_to_float(raw_st.get("bfm_mf", raw_st.get("BFM_MF", 0.0)), 0.0),
        bfm_md=_to_float(raw_st.get("bfm_md", raw_st.get("BFM_MD", 0.0)), 0.0),
        pam_act=parse_bool(raw_st.get("pam_act", raw_st.get("PAM_Act", False)), False),
        pam_mf=_to_float(raw_st.get("pam_mf", raw_st.get("PAM_MF", 0.0)), 0.0),
        pam_md=_to_float(raw_st.get("pam_md", raw_st.get("PAM_MD", 0.0)), 0.0),
    )


def _track_to_dict(tr: TrackConfig, fallback_idx: int) -> dict[str, Any]:
    return {
        "index": _to_int(tr.index, fallback_idx),
        "name": str(tr.name),
        "duration": max(0.05, _to_float(tr.duration, 1.0)),
        "audio_path": tr.audio_path,
        "subtracks": [_subtrack_to_dict(st) for st in (tr.subtracks or [])],
    }


def _track_from_json_dict(raw_tr: dict[str, Any], fallback_idx: int) -> TrackConfig:
    t_name = str(raw_tr.get("name") or raw_tr.get("m_TrackName") or raw_tr.get("Name") or f"Track-{fallback_idx:02d}")
    t_dur = max(0.05, _to_float(raw_tr.get("duration", raw_tr.get("m_TrackTime", raw_tr.get("Time", 10.0))), 10.0))
    t_idx = _to_int(raw_tr.get("index", raw_tr.get("Index", fallback_idx)), fallback_idx)
    raw_subs = raw_tr.get("subtracks") or raw_tr.get("m_SubTracks") or []
    if isinstance(raw_subs, dict):
        items = raw_subs.get("_items") or []
        size = _to_int(raw_subs.get("_size", len(items)), len(items))
        sub_dicts = [s for s in items[: max(0, size)] if isinstance(s, dict)]
    elif isinstance(raw_subs, list):
        sub_dicts = [s for s in raw_subs if isinstance(s, dict)]
    else:
        sub_dicts = []
    subs = [_subtrack_from_json_dict(sd, s_pos) for s_pos, sd in enumerate(sub_dicts)]
    audio_path = raw_tr.get("audio_path")
    if isinstance(audio_path, str) and not audio_path.strip():
        audio_path = None
    return TrackConfig(index=t_idx, name=t_name, duration=t_dur, subtracks=subs, audio_path=audio_path)


def save_session_json(filepath: str, session: SessionConfig) -> str:
    abs_fp = os.path.abspath(filepath)
    if not abs_fp.lower().endswith(".json"):
        abs_fp += ".json"
    os.makedirs(os.path.dirname(abs_fp), exist_ok=True)
    payload = {
        "format": "estim-player-json",
        "version": 1,
        "kind": "session",
        "name": session.name,
        "creator": session.creator,
        "creation": session.creation,
        "modification": session.modification,
        "channels": max(1, _to_int(session.channels, 2)),
        "is_playlist": bool(session.is_playlist),
        "tracks": [_track_to_dict(tr, i) for i, tr in enumerate(session.tracks or [])],
    }
    with open(abs_fp, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)
    return abs_fp


def save_track_json(
    filepath: str,
    track: TrackConfig,
    session_name: str = "Single Track",
    creator: str = "SmartStim",
    meter_scale: float = JSON_METER_SCALE,
) -> str:
    abs_fp = os.path.abspath(filepath)
    if not abs_fp.lower().endswith(".json"):
        abs_fp += ".json"
    os.makedirs(os.path.dirname(abs_fp), exist_ok=True)
    payload = {
        "format": "estim-player-json",
        "version": 1,
        "kind": "track",
        "session_name": session_name,
        "creator": creator,
        "track": _track_to_dict(track, _to_int(track.index, 0)),
    }
    with open(abs_fp, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)
    return abs_fp


def load_json_session_or_track(filepath: str) -> SessionConfig:
    abs_fp = os.path.abspath(filepath)
    with open(abs_fp, "r", encoding="utf-8-sig") as f:
        data = json.load(f)
    if not isinstance(data, dict):
        raise ValueError("Ungültiges JSON-Format: Root muss ein Objekt sein.")

    kind = str(data.get("kind") or "").strip().lower()
    meter_scale = _get_meter_scale_for_path(abs_fp)

    if kind == "track" or (isinstance(data.get("track"), dict) and "tracks" not in data):
        raw_tr = data.get("track") if isinstance(data.get("track"), dict) else data
        tr = _track_from_json_dict(raw_tr, _to_int(raw_tr.get("index", 0), 0))
        sess_name = str(data.get("session_name") or data.get("name") or tr.name or os.path.splitext(os.path.basename(abs_fp))[0])
        creator = str(data.get("creator") or "SmartStim")
        ch_count = max(2, len(tr.subtracks))
        return SessionConfig(
            name=sess_name,
            channels=ch_count,
            tracks=[tr],
            is_playlist=False,
            creator=creator,
            meter_scale=meter_scale,
        )

    sess_name = str(data.get("name") or data.get("Session_Name") or os.path.splitext(os.path.basename(abs_fp))[0])
    creator = str(data.get("creator") or data.get("Creator") or "SmartStim")
    creation = str(data.get("creation") or "")
    modification = str(data.get("modification") or "")
    is_playlist = bool(data.get("is_playlist", False))

    raw_tracks = data.get("tracks")
    if raw_tracks is None and isinstance(data.get("player_export"), dict):
        raw_tracks = data["player_export"].get("tracks")
    if raw_tracks is None:
        raw_tracks = data.get("m_Tracks") or []

    if isinstance(raw_tracks, dict):
        items = raw_tracks.get("_items") or []
        size = _to_int(raw_tracks.get("_size", len(items)), len(items))
        track_dicts = [t for t in items[: max(0, size)] if isinstance(t, dict)]
    elif isinstance(raw_tracks, list):
        track_dicts = [t for t in raw_tracks if isinstance(t, dict)]
    else:
        track_dicts = []

    tracks = [_track_from_json_dict(td, i) for i, td in enumerate(track_dicts)]
    channels = _to_int(data.get("channels", data.get("m_Channels", 2)), 2)
    if tracks:
        channels = max(1, channels, max((len(t.subtracks) for t in tracks), default=0))

    if str(filepath).lower().endswith(".smrtstm4"):
        for tr in tracks:
            for st in getattr(tr, "subtracks", []):
                if getattr(st, "vol", None) is None or float(getattr(st, "vol", 0.0)) <= 0.0:
                    st.vol = 0.5
                if getattr(st, "bf", None) is None or float(getattr(st, "bf", 0.0)) <= 0.0:
                    st.bf = 600.0

    return SessionConfig(
        name=sess_name,
        channels=max(1, channels),
        tracks=tracks,
        is_playlist=is_playlist,
        creator=creator,
        creation=creation,
        modification=modification,
        meter_scale=meter_scale,
    )



def load_session_or_playlist(filepath: str) -> SessionConfig:
    def _tag_loaded_session(sess_obj, fmt_hint: str):
        if sess_obj is not None:
            try:
                if not getattr(sess_obj, 'source_path', None):
                    sess_obj.source_path = filepath
                ext = Path(filepath).suffix.lstrip('.').lower()
                if fmt_hint == "smrtstim4" or not getattr(sess_obj, 'format_name', None):
                    sess_obj.format_name = fmt_hint or ext
            except Exception:
                pass
        return sess_obj

    ext = os.path.splitext(filepath)[1].lower()
    if ext == ".json":
        return _tag_loaded_session(load_json_session_or_track(filepath), "")
    if ext == ".smrtstm2":
        if _load_smartstim2_file_module is None:
            raise RuntimeError("Modul 'smrtstm2_loader.py' wurde nicht gefunden.")
        _smrt2_sess = _load_smartstim2_file_module(
            filepath,
            session_cls=SessionConfig,
            track_cls=TrackConfig,
            subtrack_cls=SubtrackConfig,
            meter_scale=SMRTSTM2_METER_SCALE,
            to_float=_to_float,
            to_int=_to_int,
            parse_bool=parse_bool,
            normalize_wave_type=_normalize_wave_type,
            sexp_loader=load_sexp_session,
        )
        for tr in _smrt2_sess.tracks:
            for st in tr.subtracks:
                if 0.0 < abs(st.vol_c) < 0.05:
                    st.vol_c = round(st.vol_c * 100.0, 6)
        return _tag_loaded_session(_smrt2_sess, "smrtstim4")
    if ext in AUDIO_FILE_EXTENSIONS:
        return _tag_loaded_session(load_single_audio_file(filepath), "")
    if ext in (".m3u", ".m3u8"):
        return _tag_loaded_session(load_m3u_playlist(filepath), "")
    if ext in (".essound", ".alass2", ".seq", ".sexp", ".lisp", ".lsp"):
        return _tag_loaded_session(load_sexp_session(filepath), "")
    try:
        with open(filepath, "r", encoding="utf-8-sig", errors="replace") as f:
            head = f.read(256).lstrip()
        if head.startswith("(") and ":session_name" in head.lower():
            sess = load_sexp_session(filepath)
            if ext not in (".essound", ".alass2"):
                sess.meter_scale = ALASS2_METER_SCALE
            return _tag_loaded_session(sess, "")
    except Exception as exc:
        print(f"[BRIGHT-AUDIT-ERR] {exc!r}")
    _xml_sess = load_session_xml(filepath)
    if ext == ".smrtstm4" or "smrtstm4" in os.path.basename(filepath).lower():
        for tr in getattr(_xml_sess, "tracks", []):
            for st in getattr(tr, "subtracks", []):
                if getattr(st, "vol", None) is None or float(getattr(st, "vol", 0.0)) <= 0.0:
                    st.vol = 0.5
                if getattr(st, "bf", None) is None or float(getattr(st, "bf", 0.0)) <= 0.0:
                    st.bf = 600.0
        return _tag_loaded_session(_xml_sess, "smrtstim4")
    return _tag_loaded_session(_xml_sess, "")


def load_m3u_playlist(filepath: str) -> SessionConfig:
    """Loads an .m3u / .m3u8 playlist as a SessionConfig with external audio files."""
    abs_m3u = os.path.abspath(filepath)
    base_dir = os.path.dirname(abs_m3u)
    playlist_name = os.path.splitext(os.path.basename(abs_m3u))[0] or "Playlist"

    with open(abs_m3u, "r", encoding="utf-8-sig", errors="replace") as f:
        lines = [line.strip() for line in f]

    tracks: List[TrackConfig] = []
    pending_title: Optional[str] = None
    pending_duration: Optional[float] = None

    for raw_line in lines:
        if not raw_line:
            continue
        if raw_line.startswith("#EXTINF:"):
            meta = raw_line[len("#EXTINF:") :]
            parts = meta.split(",", 1)
            try:
                sec = _to_float(parts[0].strip().split()[0], 0.0)
                if sec > 0:
                    pending_duration = sec
            except (ValueError, IndexError):
                pending_duration = None
            if len(parts) == 2 and parts[1].strip():
                pending_title = parts[1].strip()
            continue
        if raw_line.startswith("#"):
            continue

        entry_path = raw_line
        if not os.path.isabs(entry_path):
            entry_path = os.path.normpath(os.path.join(base_dir, entry_path))

        probed_dur = probe_audio_duration(entry_path)
        duration = pending_duration if (pending_duration and pending_duration > 0) else probed_dur
        title = pending_title or os.path.splitext(os.path.basename(entry_path))[0] or f"Track {len(tracks)}"

        tracks.append(
            TrackConfig(
                index=len(tracks),
                name=title,
                duration=max(0.05, _to_float(duration, 0.05)),
                subtracks=[],
                audio_path=entry_path,
            )
        )
        pending_title = None
        pending_duration = None

    return SessionConfig(
        name=playlist_name,
        channels=2,
        tracks=tracks,
        is_playlist=True,
        meter_scale=DEFAULT_AUDIO_METER_SCALE,
    )


class AudioFileClip:
    """Streams audio files (FLAC/WAV/OGG via soundfile) in blocks for fast startup."""

    def __init__(self, filepath: str, target_sample_rate: int = DEFAULT_SAMPLE_RATE, lang: str = "en"):
        if sf is None:
            raise RuntimeError(tr_text(lang, "err_soundfile_missing"))
        if not os.path.isfile(filepath):
            raise FileNotFoundError(tr_text(lang, "err_audio_not_found", path=filepath))

        self.is_flac = filepath.lower().endswith(".flac")
        self.meter_scale = _get_meter_scale_for_path(filepath)
        self.target_sample_rate = max(8000, _to_int(target_sample_rate, DEFAULT_SAMPLE_RATE))
        self._file = sf.SoundFile(filepath, mode="r")
        self.source_sample_rate = (
            max(1, _to_int(self._file.samplerate, self.target_sample_rate))
            if self._file.samplerate
            else self.target_sample_rate
        )
        self.channels = int(self._file.channels) if self._file.channels else 1
        self.total_source_frames = int(len(self._file))
        self.duration = max(0.05, self.total_source_frames / float(max(1, self.source_sample_rate)))
        self.total_frames = max(1, int(round(self.duration * self.target_sample_rate)))
        self._source_cursor = 0

    @property
    def cursor(self) -> int:
        if self.source_sample_rate == self.target_sample_rate:
            return self._source_cursor
        return min(
            self.total_frames,
            int(round(self._source_cursor * self.target_sample_rate / max(1, self.source_sample_rate))),
        )

    def seek_to(self, time_sec: float):
        clamped_t = max(0.0, min(_to_float(time_sec, 0.0), self.duration))
        src_frame = min(self.total_source_frames, int(round(clamped_t * self.source_sample_rate)))
        self._source_cursor = src_frame
        self._file.seek(src_frame)

    @property
    def elapsed_sec(self) -> float:
        return self._source_cursor / float(max(1, self.source_sample_rate))

    def _to_stereo(self, chunk: np.ndarray) -> np.ndarray:
        if chunk.size == 0:
            return np.zeros((0, 2), dtype=np.float32)
        if chunk.ndim == 1:
            chunk = chunk[:, None]
        if chunk.shape[1] == 1:
            return np.repeat(chunk, 2, axis=1).astype(np.float32)
        return chunk[:, :2].astype(np.float32)

    def _resample_block(self, stereo_chunk: np.ndarray, expected_frames: int) -> np.ndarray:
        if len(stereo_chunk) == 0:
            return np.zeros((0, 2), dtype=np.float32)
        if self.source_sample_rate == self.target_sample_rate:
            return stereo_chunk

        src_len = len(stereo_chunk)
        dst_len = max(1, int(round(src_len * self.target_sample_rate / max(1, self.source_sample_rate))))
        dst_len = min(dst_len, expected_frames)
        old_idx = np.linspace(0.0, src_len - 1, num=src_len, dtype=np.float64)
        new_idx = np.linspace(0.0, src_len - 1, num=dst_len, dtype=np.float64)
        left = np.interp(new_idx, old_idx, stereo_chunk[:, 0]).astype(np.float32)
        right = np.interp(new_idx, old_idx, stereo_chunk[:, 1]).astype(np.float32)
        return np.column_stack((left, right))

    def _read_resampled_slice(self, target_frames: int) -> np.ndarray:
        if target_frames <= 0:
            return np.zeros((0, 2), dtype=np.float32)
        if self.source_sample_rate == self.target_sample_rate:
            src_to_read = target_frames
        else:
            src_to_read = max(
                1,
                int(np.ceil(target_frames * self.source_sample_rate / max(1, self.target_sample_rate))),
            )
        raw_chunk = self._file.read(src_to_read, dtype="float32", always_2d=True)
        self._source_cursor = min(self.total_source_frames, int(self._file.tell()))
        stereo_chunk = self._to_stereo(raw_chunk)
        return self._resample_block(stereo_chunk, target_frames)

    def read_block(self, frames: int, master_vol: float, loop_track: bool = False) -> tuple[np.ndarray, np.ndarray]:
        safe_frames = max(1, _to_int(frames, 1))
        safe_vol = _to_float(master_vol, 0.7)

        resampled = self._read_resampled_slice(safe_frames)
        wrapped = False

        if len(resampled) < safe_frames and loop_track and self.total_source_frames > 0:
            missing = safe_frames - len(resampled)
            tail = resampled.copy()
            self._file.seek(0)
            self._source_cursor = 0
            head = self._read_resampled_slice(missing)
            if len(tail) > 0 and len(head) > 0:
                fade_sec = max(0.0, _to_float(globals().get("FLAC_LOOP_FADE_SEC", 0.025), 0.025))
                if fade_sec > 0.0:
                    fade_samples = max(1, int(round(fade_sec * self.target_sample_rate)))
                    xfade = min(fade_samples, len(tail), len(head))
                else:
                    xfade = min(256, len(tail), len(head))
                t = np.linspace(0.0, np.pi, xfade, dtype=np.float32)
                fade_out = (0.5 * (1.0 + np.cos(t)))[:, None]
                fade_in = (0.5 * (1.0 - np.cos(t)))[:, None]
                tail[-xfade:] = tail[-xfade:] * fade_out + head[:xfade] * fade_in
                resampled = np.vstack((tail, head[xfade:])) if len(head) > xfade else tail
            else:
                resampled = head if len(head) > 0 else tail
            wrapped = True

        if len(resampled) < safe_frames:
            pad = np.zeros((safe_frames - len(resampled), 2), dtype=np.float32)
            raw_out = np.vstack((resampled, pad))
        else:
            raw_out = resampled[:safe_frames]

        self._last_loop_wrapped = wrapped
        raw_out = _to_float32_stereo(raw_out, safe_frames)
        scaled_out = _to_float32_stereo(raw_out * safe_vol, safe_frames)
        return scaled_out, raw_out

    def close(self):
        try:
            self._file.close()
        except Exception:
            pass

    def __del__(self):
        self.close()


class SmartStimSynthesizer:
    """Synthesizes a track chunk in real time for stereo/multichannel output."""

    def __init__(self, sample_rate: int = DEFAULT_SAMPLE_RATE, meter_scale: float = DEFAULT_AUDIO_METER_SCALE):
        self.sample_rate = max(8000, _to_int(sample_rate, DEFAULT_SAMPLE_RATE))
        self.meter_scale = _to_float(meter_scale, DEFAULT_AUDIO_METER_SCALE)
        self.phases: List[float] = []
        self.bfm_phases: List[float] = []
        self.pam_phases: List[float] = []
        self.elapsed_in_track: float = 0.0

    def set_meter_scale(self, meter_scale: float):
        self.meter_scale = _to_float(meter_scale, DEFAULT_AUDIO_METER_SCALE)

    def reset_for_track(self, num_channels: int):
        ch_count = max(1, _to_int(num_channels, 2))
        self.phases = [0.0] * ch_count
        self.bfm_phases = [0.0] * ch_count
        self.pam_phases = [0.0] * ch_count
        self.elapsed_in_track = 0.0

    def continue_for_track(self, num_channels: int, carry_sec: float = 0.0):
        """Carries phases and timeline across a gapless track transition."""
        ch_count = max(1, _to_int(num_channels, 2))
        if len(self.phases) != ch_count:
            self.phases = (self.phases + [0.0] * ch_count)[:ch_count]
            self.bfm_phases = (self.bfm_phases + [0.0] * ch_count)[:ch_count]
            self.pam_phases = (self.pam_phases + [0.0] * ch_count)[:ch_count]
        self.elapsed_in_track = max(0.0, _to_float(carry_sec, 0.0))

    def seek_to(self, time_sec: float, track: TrackConfig):
        """Sets track time and modulator/carrier phases consistently to time_sec."""
        dur = max(0.05, _to_float(track.duration, 0.05))
        clamped_t = max(0.0, min(_to_float(time_sec, 0.0), dur))
        num_channels = max(2, len(track.subtracks))
        self.phases = [0.0] * num_channels
        self.bfm_phases = [0.0] * num_channels
        self.pam_phases = [0.0] * num_channels
        self.elapsed_in_track = clamped_t

        for ch in range(num_channels):
            if ch >= len(track.subtracks):
                continue
            st = track.subtracks[ch]
            base_freq = _to_float(st.bf, 0.0) if st.bf is not None else 0.0
            bfm_mf = _to_float(st.bfm_mf, 0.0)
            bfm_md = _to_float(st.bfm_md, 0.0)
            pam_mf = _to_float(st.pam_mf, 0.0)

            if st.bfm_act and bfm_mf > 0.0:
                self.bfm_phases[ch] = float(np.mod(2.0 * np.pi * bfm_mf * clamped_t, 2.0 * np.pi))
                mod_integral = base_freq * clamped_t
                if bfm_md != 0.0:
                    mod_integral += (bfm_md / (2.0 * np.pi * bfm_mf)) * (
                        1.0 - np.cos(2.0 * np.pi * bfm_mf * clamped_t)
                    )
                self.phases[ch] = float(np.mod(2.0 * np.pi * mod_integral, 2.0 * np.pi))
            else:
                self.phases[ch] = float(np.mod(2.0 * np.pi * max(0.0, base_freq) * clamped_t, 2.0 * np.pi))

            if st.pam_act and pam_mf > 0.0:
                self.pam_phases[ch] = float(np.mod(2.0 * np.pi * pam_mf * clamped_t, 2.0 * np.pi))

    def render_block(
        self, track: TrackConfig, frames: int, master_vol: float
    ) -> tuple[np.ndarray, np.ndarray]:
        """Returns (output_audio_with_master_vol, unscaled_signal_for_meter)."""
        safe_frames = max(1, _to_int(frames, 1))
        safe_vol = _to_float(master_vol, 0.7)
        out_channels = max(2, len(track.subtracks))
        raw_output = np.zeros((safe_frames, out_channels), dtype=np.float32)

        t_arr = self.elapsed_in_track + np.arange(safe_frames, dtype=np.float64) / self.sample_rate

        for ch in range(out_channels):
            if ch >= len(track.subtracks):
                continue
            st = track.subtracks[ch]
            wave_type = _normalize_wave_type(getattr(st, "wave_type", "sine"), "sine")
            lfo_wave_type = _normalize_wave_type(getattr(st, "lfo_wave_type", wave_type), wave_type)
            st_vol = _to_float(st.vol, 0.0)
            vol_start_pct = st_vol * 100.0 if 0.0 < st_vol <= 1.0 else st_vol
            vol_start_pct = max(0.0, min(100.0, vol_start_pct))

            st_sine_mix = max(0.0, min(0.9, _to_float(getattr(st, "sine_mix", 0.0), 0.0)))
            st_vol_c = _to_float(st.vol_c, 0.0)
            ramp_sec = max(0.0, _to_float(st.vol_ramp_sec, 0.0))
            _ramp_cap_pct = _normalize_vol_cap_pct(getattr(st, "vol_cap_pct", 100.0))
            _ramp_cap_ratio = _ramp_cap_pct / 100.0

            if abs(st_vol_c) > 1e-9:
                vol_pct_arr = np.clip(vol_start_pct + st_vol_c * t_arr, 0.0, _ramp_cap_pct)
                vol_arr = np.minimum(vol_pct_arr / 100.0, _ramp_cap_ratio)
            elif ramp_sec > 0.0:
                progress_ramp = np.clip(t_arr / ramp_sec, 0.0, 1.0)
                start_ratio = min(vol_start_pct / 100.0, _ramp_cap_ratio)
                vol_arr = np.clip(
                    start_ratio + (_ramp_cap_ratio - start_ratio) * progress_ramp,
                    0.0,
                    _ramp_cap_ratio,
                )
            else:
                vol_arr = np.full(safe_frames, min(vol_start_pct / 100.0, _ramp_cap_ratio), dtype=np.float64)

            gate = np.ones(safe_frames, dtype=np.float64)
            _gate_flag = bool(getattr(self, 'gate_allass2_smrtstim4', False)) if 'self' in locals() else bool(globals().get('_ACTIVE_GATE_ALLASS2_SMRTSTIM4', False))
            _raw_ton, _raw_toff = _resolve_allass2_smrtstim4_gate(
                _gate_flag,
                st.t_on,
                st.t_off,
                locals().get('source_path'),
                locals().get('format_name'),
                getattr(locals().get('session'), 'source_path', ''),
                getattr(locals().get('session'), 'format_name', ''),
                getattr(getattr(self, 'session', None), 'source_path', '') if 'self' in locals() else '',
                getattr(getattr(self, 'session', None), 'format_name', '') if 'self' in locals() else '',
                getattr(locals().get('track'), 'audio_path', ''),
                getattr(locals().get('track'), 'name', ''),
            )
            t_on_val = _to_float(_raw_ton, 0.0) if _raw_ton is not None else 0.0
            if t_on_val > 0.0:
                t_off_val = _to_float(_raw_toff, 0.0) if _raw_toff is not None else 0.0
                period = t_on_val + t_off_val
                if period > 0.0:
                    cycle_pos = np.mod(t_arr, period)
                    gate = np.where(cycle_pos <= t_on_val, 1.0, 0.0)

            base_freq = _to_float(st.bf, 0.0) if st.bf is not None else 0.0
            bfm_mf = _to_float(st.bfm_mf, 0.0)
            bfm_md = _to_float(st.bfm_md, 0.0)
            if st.bfm_act and bfm_mf > 0.0:
                bfm_inc = 2.0 * np.pi * bfm_mf / self.sample_rate
                bfm_phase_arr = self.bfm_phases[ch] + np.arange(safe_frames, dtype=np.float64) * bfm_inc
                self.bfm_phases[ch] = float(np.mod(bfm_phase_arr[-1] + bfm_inc, 2.0 * np.pi))
                bfm_lfo = _eval_waveform(lfo_wave_type, bfm_phase_arr)
                mod_freq = np.maximum(0.0, base_freq + bfm_md * bfm_lfo)
            else:
                mod_freq = np.full(safe_frames, max(0.0, base_freq), dtype=np.float64)

            has_carrier = bool(np.any(mod_freq > 0.0))
            if has_carrier:
                phase_incs = 2.0 * np.pi * mod_freq / self.sample_rate
                phase_arr = self.phases[ch] + np.cumsum(phase_incs)
                self.phases[ch] = float(np.mod(phase_arr[-1], 2.0 * np.pi))
                _sine_mix = max(0.0, min(0.9, _to_float(getattr(st, "sine_mix", 0.0), 0.0)))
                if _sine_mix > 0.0:
                    _sine_sig = _eval_waveform("sine", phase_arr)
                    _sq_sig = _eval_waveform("square", phase_arr)
                    if "_mix_sine_square_signal" in globals():
                        carrier = _mix_sine_square_signal(_sine_sig, _sq_sig, _sine_mix)
                    else:
                        carrier = (_sine_mix * _sine_sig) + ((1.0 - _sine_mix) * _sq_sig)
                else:
                    carrier = _eval_waveform(wave_type, phase_arr)
            else:
                carrier = np.zeros(safe_frames, dtype=np.float64)

            pam_mf = _to_float(st.pam_mf, 0.0)
            pam_md = _to_float(st.pam_md, 0.0)
            if st.pam_act and pam_mf > 0.0:
                pam_inc = 2.0 * np.pi * pam_mf / self.sample_rate
                pam_phase_arr = self.pam_phases[ch] + np.arange(safe_frames, dtype=np.float64) * pam_inc
                self.pam_phases[ch] = float(np.mod(pam_phase_arr[-1] + pam_inc, 2.0 * np.pi))
                pam_lfo = 0.5 * (1.0 + _eval_waveform(lfo_wave_type, pam_phase_arr))
                depth = abs(pam_md) / 100.0
                if pam_md < 0.0:
                    pam_gain = 1.0 - depth * pam_lfo
                else:
                    pam_gain = 1.0 - depth * (1.0 - pam_lfo)

                if not np.any(carrier != 0.0):
                    carrier = (pam_lfo - 0.5) * 0.4
                else:
                    carrier = carrier * pam_gain

            _cap_ratio = _normalize_vol_cap_pct(getattr(st, "vol_cap_pct", 100.0)) / 100.0
            att_env = _build_t_att_envelope(t_arr, getattr(st, "t_att", 0.0), t_on_sec=0.0)
            gate = gate * att_env
            eff_vol_arr = np.minimum(vol_arr, _cap_ratio)
            raw_signal = carrier * gate * eff_vol_arr * 0.25
            raw_output[:, ch] = _to_float32_stereo(np.column_stack((raw_signal, raw_signal)), safe_frames)[:, 0]

        clean_raw = _to_float32_stereo(raw_output, safe_frames)
        clean_scaled = _to_float32_stereo(clean_raw * safe_vol, safe_frames)
        self.elapsed_in_track += safe_frames / self.sample_rate
        return clean_scaled, clean_raw


def render_tracks_stereo(
    tracks: List[TrackConfig],
    sample_rate: int = DEFAULT_SAMPLE_RATE,
    master_vol: float = 0.7,
    pan: float = 0.0,
    lang: str = "en",
    export_gain: float = 1.0,
    session: Optional[SessionConfig] = None,
) -> np.ndarray:
    """Renders a list of tracks in stereo (float32, N x 2) with optional export gain."""
    safe_sr = max(8000, _to_int(sample_rate, DEFAULT_SAMPLE_RATE))
    safe_vol = max(0.0, min(1.0, _to_float(master_vol, 0.7)))
    safe_pan = max(-1.0, min(1.0, _to_float(pan, 0.0)))
    safe_gain = max(0.0, _to_float(export_gain, 1.0))
    synth = SmartStimSynthesizer(sample_rate=safe_sr)
    chunks: List[np.ndarray] = []

    for track in tracks:
        if track.audio_path:
            clip = AudioFileClip(track.audio_path, target_sample_rate=safe_sr, lang=lang)
            try:
                rendered = 0
                gate_enabled = bool(globals().get("_ACTIVE_GATE_ALLASS2_SMRTSTIM4", False))
                first_sub = track.subtracks[0] if getattr(track, "subtracks", None) else None
                raw_ton = getattr(first_sub, "t_on", getattr(track, "t_on", None))
                raw_toff = getattr(first_sub, "t_off", getattr(track, "t_off", None))
                eff_ton, eff_toff = _resolve_allass2_smrtstim4_gate(
                    gate_enabled,
                    raw_ton,
                    raw_toff,
                    getattr(session, "source_path", ""),
                    getattr(session, "format_name", ""),
                    getattr(session, "name", ""),
                    track.audio_path,
                    getattr(track, "name", ""),
                )
                ton_val = _to_float(eff_ton, 0.0) if eff_ton is not None else 0.0
                toff_val = _to_float(eff_toff, 0.0) if eff_toff is not None else 0.0
                period = ton_val + toff_val
                while rendered < clip.total_frames:
                    n = min(BLOCKSIZE, clip.total_frames - rendered)
                    scaled_audio, _ = clip.read_block(n, safe_vol)
                    stereo_blk = _apply_pan_stereo(_to_float32_stereo(scaled_audio, n), safe_pan)
                    if ton_val > 0.0 and period > 0.0:
                        t_arr = (rendered + np.arange(n, dtype=np.float64)) / safe_sr
                        gate_mask = (np.mod(t_arr, period) <= ton_val).astype(np.float32)[:, None]
                        stereo_blk = stereo_blk * gate_mask
                    chunks.append(_apply_export_gain(stereo_blk, safe_gain))
                    rendered += n
            finally:
                clip.close()
            continue

        dur = max(0.05, _to_float(track.duration, 0.05))
        total_frames = max(1, int(round(dur * safe_sr)))
        synth.reset_for_track(max(2, len(track.subtracks)))
        rendered = 0
        while rendered < total_frames:
            n = min(BLOCKSIZE, total_frames - rendered)
            scaled_audio, _ = synth.render_block(track, n, safe_vol)
            stereo_blk = _apply_pan_stereo(_to_float32_stereo(scaled_audio, n), safe_pan)
            chunks.append(_apply_export_gain(stereo_blk, safe_gain))
            rendered += n

    if not chunks:
        return np.zeros((1, 2), dtype=np.float32)
    return np.ascontiguousarray(np.vstack(chunks), dtype=np.float32)


def write_flac_file(filepath: str, audio: np.ndarray, sample_rate: int = DEFAULT_SAMPLE_RATE, lang: str = "en"):
    """Writes stereo audio as a .flac file (via soundfile)."""
    if sf is None:
        raise RuntimeError(tr_text(lang, "err_soundfile_missing"))
    os.makedirs(os.path.dirname(os.path.abspath(filepath)), exist_ok=True)
    sf.write(filepath, audio, max(8000, _to_int(sample_rate, DEFAULT_SAMPLE_RATE)), format="FLAC", subtype="PCM_24")


class CenterBalanceSlider(ctk.CTkCanvas):
    """Balance slider (-1.0 to +1.0) whose active highlight expands from center (0.0) to L or R."""

    def __init__(
        self,
        master,
        from_: float = -1.0,
        to: float = 1.0,
        width: int = 120,
        height: int = 20,
        command=None,
        track_color: str = "#3a3f47",
        active_color: str = "#3b8ed0",
        thumb_color: str = "#dce4ee",
        thumb_hover_color: str = "#ffffff",
        **kwargs,
    ):
        bg_color = kwargs.pop("bg", None) or kwargs.pop("fg_color", None)
        if bg_color is None:
            parent_bg = master.cget("fg_color")
            if isinstance(parent_bg, (list, tuple)):
                bg_color = parent_bg[1] if len(parent_bg) > 1 else parent_bg[0]
            else:
                bg_color = parent_bg or "#2b2b2b"

        super().__init__(
            master,
            width=width,
            height=height,
            bg=bg_color,
            highlightthickness=0,
            bd=0,
            **kwargs,
        )
        self.from_val = float(from_)
        self.to_val = float(to)
        self.command = command
        self.track_color = track_color
        self.active_color = active_color
        self.thumb_color = thumb_color
        self.thumb_hover_color = thumb_hover_color
        self._hover = False
        self._dragging = False
        self._value = 0.0

        self.bind("<Configure>", lambda _e: self._redraw())
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self.bind("<Button-1>", self._on_press)
        self.bind("<B1-Motion>", self._on_drag)
        self.bind("<ButtonRelease-1>", self._on_release)

    def _on_enter(self, _event):
        self._hover = True
        self._redraw()

    def _on_leave(self, _event):
        self._hover = False
        self._redraw()

    def _x_to_val(self, x: float) -> float:
        w = max(1, self.winfo_width())
        pad = 8.0
        usable = max(1.0, w - 2.0 * pad)
        ratio = max(0.0, min(1.0, (float(x) - pad) / usable))
        return self.from_val + ratio * (self.to_val - self.from_val)

    def _val_to_x(self, val: float) -> float:
        w = max(1, self.winfo_width())
        pad = 8.0
        usable = max(1.0, w - 2.0 * pad)
        span = self.to_val - self.from_val
        ratio = 0.5 if abs(span) < 1e-9 else (float(val) - self.from_val) / span
        ratio = max(0.0, min(1.0, ratio))
        return pad + ratio * usable

    def set(self, value: float):
        clamped = max(self.from_val, min(self.to_val, _to_float(value, 0.0)))
        self._value = clamped
        self._redraw()

    def get(self) -> float:
        return self._value

    def _on_press(self, event):
        self._dragging = True
        new_val = self._x_to_val(event.x)
        self.set(new_val)
        if callable(self.command):
            self.command(self._value)

    def _on_drag(self, event):
        if not self._dragging:
            return
        new_val = self._x_to_val(event.x)
        self.set(new_val)
        if callable(self.command):
            self.command(self._value)

    def _on_release(self, event):
        self._dragging = False
        self.event_generate("<ButtonRelease-1>", x=event.x, y=event.y)

    @staticmethod
    def _round_rect_coords(x1: float, y1: float, x2: float, y2: float, r: float):
        r = max(0.0, min(r, abs(x2 - x1) / 2.0, abs(y2 - y1) / 2.0))
        if r <= 0.5:
            return [x1, y1, x2, y1, x2, y2, x1, y2]
        return [
            x1 + r, y1,
            x2 - r, y1,
            x2, y1,
            x2, y1 + r,
            x2, y2 - r,
            x2, y2,
            x2 - r, y2,
            x1 + r, y2,
            x1, y2,
            x1, y2 - r,
            x1, y1 + r,
            x1, y1,
        ]

    def _redraw(self):
        self.delete("all")
        w = max(20, self.winfo_width())
        h = max(12, self.winfo_height())
        cy = h / 2.0
        pad = 8.0
        track_h = 6.0
        x_start = pad
        x_end = max(pad + 1.0, w - pad)
        x_center = self._val_to_x(0.0)
        x_thumb = self._val_to_x(self._value)

        self.create_polygon(
            self._round_rect_coords(x_start, cy - track_h / 2.0, x_end, cy + track_h / 2.0, track_h / 2.0),
            smooth=True,
            fill=self.track_color,
            outline="",
        )

        if abs(x_thumb - x_center) >= 0.5:
            left_x = min(x_center, x_thumb)
            right_x = max(x_center, x_thumb)
            self.create_polygon(
                self._round_rect_coords(left_x, cy - track_h / 2.0, right_x, cy + track_h / 2.0, track_h / 2.0),
                smooth=True,
                fill=self.active_color,
                outline="",
            )

        self.create_line(x_center, cy - 5.0, x_center, cy + 5.0, fill="#8b949e", width=1)

        r = 7.0
        fill_thumb = self.thumb_hover_color if (self._hover or self._dragging) else self.thumb_color
        self.create_oval(
            x_thumb - r,
            cy - r,
            x_thumb + r,
            cy + r,
            fill=fill_thumb,
            outline="#1f6aa5",
            width=1,
        )


class StereoVuMeter(ctk.CTkFrame):
    """Fast stereo VU meter with two CustomTkinter progress bars (L / R) and a 0-100 scale."""

    def __init__(self, master, width: int = 230, height: int = 68, gain: float = 2.0, **kwargs):
        super().__init__(
            master,
            width=width,
            height=height,
            fg_color="#1a1d24",
            border_width=1,
            border_color="#2d333b",
            **kwargs,
        )
        self.gain = _to_float(gain, 2.0)
        self._left_level = 0.0
        self._right_level = 0.0
        self._left_color = "#2ecc71"
        self._right_color = "#2ecc71"

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure((0, 1), weight=1)
        self.grid_rowconfigure(2, weight=0)

        ctk.CTkLabel(self, text="L", width=18, font=ctk.CTkFont(family="Consolas", size=11, weight="bold")).grid(
            row=0, column=0, padx=(8, 4), pady=(5, 2)
        )
        self.bar_left = ctk.CTkProgressBar(self, height=11, progress_color=self._left_color)
        self.bar_left.set(0.0)
        self.bar_left.grid(row=0, column=1, padx=(0, 8), pady=(5, 2), sticky="ew")

        ctk.CTkLabel(self, text="R", width=18, font=ctk.CTkFont(family="Consolas", size=11, weight="bold")).grid(
            row=1, column=0, padx=(8, 4), pady=(2, 1)
        )
        self.bar_right = ctk.CTkProgressBar(self, height=11, progress_color=self._right_color)
        self.bar_right.set(0.0)
        self.bar_right.grid(row=1, column=1, padx=(0, 8), pady=(2, 1), sticky="ew")

        self.scale_canvas = tk.Canvas(
            self,
            height=15,
            bg="#1a1d24",
            highlightthickness=0,
            bd=0,
        )
        self.scale_canvas.grid(row=2, column=1, padx=(0, 8), pady=(0, 4), sticky="ew")
        self.scale_canvas.bind("<Configure>", lambda _e: self._redraw_scale())
        self.after(0, self._redraw_scale)

    def _redraw_scale(self):
        if not hasattr(self, "scale_canvas") or not self.scale_canvas.winfo_exists():
            return
        self.scale_canvas.delete("all")
        w = max(20, int(self.scale_canvas.winfo_width()))
        pad = 2.0
        usable = max(1.0, w - 2.0 * pad)

        for tick in (0, 20, 40, 60, 80, 100):
            ratio = tick / 100.0
            x = pad + ratio * usable
            self.scale_canvas.create_line(x, 0, x, 4, fill="#7d8590", width=1)
            if tick == 0:
                anchor = "w"
                tx = x
            elif tick == 100:
                anchor = "e"
                tx = x
            else:
                anchor = "center"
                tx = x
            self.scale_canvas.create_text(
                tx,
                10,
                text=str(tick),
                fill="#9ea7b3",
                font=("Consolas", 8),
                anchor=anchor,
            )

    @staticmethod
    def _bar_color(ratio: float) -> str:
        if ratio >= 0.85:
            return "#e5484d"
        if ratio >= 0.60:
            return "#f5b041"
        return "#2ecc71"

    def set_levels(self, left: float, right: float):
        left_val = max(0.0, min(1.0, _to_float(left, 0.0) * self.gain))
        right_val = max(0.0, min(1.0, _to_float(right, 0.0) * self.gain))

        decay = 0.14
        next_left = max(left_val, self._left_level - decay)
        next_right = max(right_val, self._right_level - decay)

        if abs(next_left - self._left_level) >= 0.005:
            self._left_level = next_left
            self.bar_left.set(self._left_level)
        new_l_col = self._bar_color(self._left_level)
        if new_l_col != self._left_color:
            self._left_color = new_l_col
            self.bar_left.configure(progress_color=new_l_col)

        if abs(next_right - self._right_level) >= 0.005:
            self._right_level = next_right
            self.bar_right.set(self._right_level)
        new_r_col = self._bar_color(self._right_level)
        if new_r_col != self._right_color:
            self._right_color = new_r_col
            self.bar_right.configure(progress_color=new_r_col)

    def reset(self):
        self._left_level = 0.0
        self._right_level = 0.0
        self._left_color = "#2ecc71"
        self._right_color = "#2ecc71"
        self.bar_left.set(0.0)
        self.bar_right.set(0.0)
        self.bar_left.configure(progress_color="#2ecc71")
        self.bar_right.configure(progress_color="#2ecc71")


def _sine_mix_to_editor_label(sine_mix: float, lang: str = "de") -> str:
    mix = max(0.0, min(0.9, _to_float(sine_mix, 0.0)))
    pct = int(round(mix * 100 / 10.0) * 10)
    if pct <= 0:
        return "0% (Aus)" if lang != "en" else "0% (Off)"
    return f"{pct}%Si / {100 - pct}%Sq"


def _editor_label_to_sine_mix(label: str) -> float:
    txt = (label or "").strip()
    if not txt or txt.startswith("0%"):
        return 0.0
    digits = "".join(ch for ch in txt.split("%", 1)[0] if ch.isdigit())
    if not digits:
        return 0.0
    return max(0.0, min(0.9, int(digits) / 100.0))



_VOL_CAP_PCT_VALUES = ["100%", "90%", "80%", "70%", "60%", "50%", "40%", "30%", "20%", "10%"]

def _normalize_vol_cap_pct(val) -> float:
    if val is None or isinstance(val, bool):
        return 100.0
    if isinstance(val, str):
        cleaned = val.strip().rstrip("%").replace(",", ".")
        if not cleaned:
            return 100.0
        val = cleaned
    try:
        v = float(_to_float(val, 100.0))
    except (TypeError, ValueError):
        return 100.0
    if v != v or v in (float("inf"), float("-inf")):
        return 100.0
    return max(0.0, min(100.0, v))

def _vol_cap_to_editor_label(pct) -> str:
    v = _normalize_vol_cap_pct(pct)
    nearest = min((int(x[:-1]) for x in _VOL_CAP_PCT_VALUES), key=lambda n: abs(n - v))
    return f"{nearest}%"

def _editor_label_to_vol_cap_pct(label: str) -> float:
    digits = "".join(ch for ch in str(label or "") if ch.isdigit())
    return _normalize_vol_cap_pct(digits if digits else 100.0)

class _ChannelEditorCard(ctk.CTkFrame):
    """Form card for configuring a single S-Expression channel (:CHANNEL 0 / 1)."""

    def __init__(self, master, title: str, lang: str, **kwargs):
        super().__init__(master, **kwargs)
        self.lang = lang
        self.grid_columnconfigure((1, 3), weight=1)

        ctk.CTkLabel(self, text=title, font=ctk.CTkFont(size=13, weight="bold")).grid(
            row=0, column=0, columnspan=4, padx=10, pady=(8, 4), sticky="w"
        )

        self.entry_bf = self._add_field(1, 0, "creator_bf", "280")
        self.entry_vol = self._add_field(1, 2, "creator_vol", "80")

        self.entry_volc = self._add_field(2, 0, "creator_volc", "0")
        self.entry_vol_ramp = self._add_field(2, 2, "creator_vol_ramp", "0")

        self.entry_ton = self._add_field(3, 0, "creator_ton", "")
        self.entry_toff = self._add_field(3, 2, "creator_toff", "")

        ctk.CTkLabel(self, text=tr_text(self.lang, "creator_wave"), anchor="w").grid(
            row=4, column=0, padx=(10, 4), pady=3, sticky="w"
        )
        self.option_wave = ctk.CTkOptionMenu(self, values=_wave_display_values(self.lang))
        self.option_wave.set(_wave_key_to_display("sine", self.lang))
        self.option_wave.grid(row=4, column=1, padx=(4, 10), pady=3, sticky="ew")

        ctk.CTkLabel(self, text=tr_text(self.lang, "creator_lfo_wave"), anchor="w").grid(
            row=4, column=2, padx=(10, 4), pady=3, sticky="w"
        )
        self.option_lfo_wave = ctk.CTkOptionMenu(self, values=_wave_display_values(self.lang))
        self.option_lfo_wave.set(_wave_key_to_display("sine", self.lang))
        self.option_lfo_wave.grid(row=4, column=3, padx=(4, 10), pady=3, sticky="ew")

        self.lbl_sine_mix = ctk.CTkLabel(self, text=("Sine/Sq Mix:" if lang == "en" else "Sinus/Sq-Mix:"))
        self.lbl_sine_mix.grid(row=4, column=4, padx=(10, 4), pady=4, sticky="w")
        mix_values = [
            _sine_mix_to_editor_label(i / 10.0, lang) for i in range(0, 10)
        ]
        self.combo_sine_mix = ctk.CTkComboBox(self, values=mix_values, width=150, state="readonly")
        self.combo_sine_mix.set(mix_values[0])
        self.combo_sine_mix.grid(row=4, column=5, padx=(0, 10), pady=4, sticky="ew")
        self._cap_frame = ctk.CTkFrame(self, fg_color="transparent")
        self._cap_frame.grid(row=2, column=4, columnspan=2, padx=(10, 10), pady=3, sticky="w")
        self.lbl_vol_cap = ctk.CTkLabel(self._cap_frame, text=("Max Vol:" if lang == "en" else "Max-Vol:"))
        self.lbl_vol_cap.pack(side="left", padx=(0, 4))
        self.combo_vol_cap = ctk.CTkComboBox(self._cap_frame, values=_VOL_CAP_PCT_VALUES, width=86, state="readonly")
        self.combo_vol_cap.set("100%")
        self.combo_vol_cap.pack(side="left")

        self.chk_bfm = ctk.CTkCheckBox(self, text=tr_text(lang, "creator_bfm_act"), command=self._sync_states)
        self.chk_bfm.grid(row=5, column=0, columnspan=2, padx=10, pady=4, sticky="w")

        self.entry_bfm_mf = self._add_field(6, 0, "creator_bfm_mf", "0.4")
        self.entry_bfm_md = self._add_field(6, 2, "creator_bfm_md", "0.1")

        self.chk_pam = ctk.CTkCheckBox(self, text=tr_text(lang, "creator_pam_act"), command=self._sync_states)
        self.chk_pam.grid(row=7, column=0, columnspan=2, padx=10, pady=4, sticky="w")

        self.entry_pam_mf = self._add_field(8, 0, "creator_pam_mf", "0.5")
        self.entry_pam_md = self._add_field(8, 2, "creator_pam_md", "50")

    def _add_field(self, row: int, col: int, label_key: str, default_val: str) -> ctk.CTkEntry:
        ctk.CTkLabel(self, text=tr_text(self.lang, label_key), anchor="w").grid(
            row=row, column=col, padx=(10, 4), pady=3, sticky="w"
        )
        ent = ctk.CTkEntry(self, width=85)
        ent.insert(0, default_val)
        ent.grid(row=row, column=col + 1, padx=(4, 10), pady=3, sticky="ew")
        return ent

    def _sync_states(self):
        bfm_on = bool(self.chk_bfm.get())
        for w in (self.entry_bfm_mf, self.entry_bfm_md):
            w.configure(state="normal" if bfm_on else "disabled")
        pam_on = bool(self.chk_pam.get())
        for w in (self.entry_pam_mf, self.entry_pam_md):
            w.configure(state="normal" if pam_on else "disabled")

    @staticmethod
    def _set_entry(ent: ctk.CTkEntry, val: Any):
        ent.configure(state="normal")
        ent.delete(0, "end")
        if val is not None and str(val) != "":
            ent.insert(0, str(val))

    def get_wave_key(self) -> str:
        return _wave_display_to_key(self.option_wave.get(), self.lang)

    def set_wave_key(self, wave_key: str):
        self.option_wave.set(_wave_key_to_display(wave_key, self.lang))

    def get_lfo_wave_key(self) -> str:
        return _wave_display_to_key(self.option_lfo_wave.get(), self.lang)

    def set_lfo_wave_key(self, wave_key: str):
        self.option_lfo_wave.set(_wave_key_to_display(wave_key, self.lang))

    def load_subtrack(self, st: SubtrackConfig, gate_enabled: bool = False, gate_hints=()):
        self._set_entry(self.entry_bf, _fmt_num(_to_float(st.bf, 280.0)) if st.bf is not None else "")
        raw_vol = _to_float(st.vol, 0.8)
        vol_disp = raw_vol * 100.0 if (0.0 < raw_vol < 1.0 or raw_vol == 1.0) else raw_vol
        self._set_entry(self.entry_vol, _fmt_num(max(0.0, min(100.0, vol_disp))))
        self._set_entry(self.entry_volc, _fmt_num(_to_float(st.vol_c, 0.0)))
        self._set_entry(self.entry_vol_ramp, _fmt_num(max(0.0, _to_float(st.vol_ramp_sec, 0.0))))
        if hasattr(self, "combo_vol_cap") and callable(globals().get("_vol_cap_to_editor_label")):
            try:
                _cap_pct = _normalize_vol_cap_pct(getattr(st, "vol_cap_pct", 100.0))
                self.combo_vol_cap.set(_vol_cap_to_editor_label(_cap_pct))
            except Exception:
                pass
        eff_ton, eff_toff = st.t_on, st.t_off
        self._set_entry(self.entry_ton, _fmt_num(_to_float(eff_ton, 0.0)) if eff_ton is not None else "")
        self._set_entry(self.entry_toff, _fmt_num(_to_float(eff_toff, 0.0)) if eff_toff is not None else "")
        wave_k = _normalize_wave_type(getattr(st, "wave_type", "sine"), "sine")
        self.set_wave_key(wave_k)
        self.set_lfo_wave_key(_normalize_wave_type(getattr(st, "lfo_wave_type", wave_k), wave_k))
        if hasattr(self, "combo_sine_mix") and callable(globals().get("_sine_mix_to_editor_label")):
            try:
                _mix_val = max(0.0, min(0.9, _to_float(getattr(st, "sine_mix", 0.0), 0.0)))
                self.combo_sine_mix.set(_sine_mix_to_editor_label(_mix_val, self.lang))
            except Exception:
                pass

        if st.bfm_act:
            self.chk_bfm.select()
        else:
            self.chk_bfm.deselect()
        self._set_entry(self.entry_bfm_mf, _fmt_num(_to_float(st.bfm_mf, 0.4)))
        self._set_entry(self.entry_bfm_md, _fmt_num(_to_float(st.bfm_md, 0.1)))

        if st.pam_act:
            self.chk_pam.select()
        else:
            self.chk_pam.deselect()
        self._set_entry(self.entry_pam_mf, _fmt_num(_to_float(st.pam_mf, 0.5)))
        self._set_entry(self.entry_pam_md, _fmt_num(_to_float(st.pam_md, 50.0)))
        self._sync_states()

    def build_subtrack(self, ch_index: int) -> SubtrackConfig:
        bf_txt = self.entry_bf.get().strip()
        bf_val = _to_float(bf_txt, 280.0) if bf_txt else None
        vol_raw = _to_float(self.entry_vol.get().strip(), 80.0)
        vol_norm = max(0.0, min(1.0, vol_raw / 100.0 if vol_raw > 1.0 else vol_raw))
        ton_txt = self.entry_ton.get().strip()
        toff_txt = self.entry_toff.get().strip()
        return SubtrackConfig(
            index=ch_index,
            bf=bf_val,
            vol=vol_norm,
            vol_c=_to_float(self.entry_volc.get().strip(), 0.0),
            vol_ramp_sec=max(0.0, _to_float(self.entry_vol_ramp.get().strip(), 0.0)),
            t_on=_to_float(ton_txt, 0.0) if ton_txt else None,
            t_off=_to_float(toff_txt, 0.0) if toff_txt else None,
            sine_mix=(_editor_label_to_sine_mix(self.combo_sine_mix.get()) if hasattr(self, "combo_sine_mix") else 0.0),
            wave_type=self.get_wave_key(),
            lfo_wave_type=self.get_lfo_wave_key(),
            bfm_act=bool(self.chk_bfm.get()),
            bfm_mf=_to_float(self.entry_bfm_mf.get().strip(), 0.0),
            bfm_md=_to_float(self.entry_bfm_md.get().strip(), 0.0),
            pam_act=bool(self.chk_pam.get()),
            pam_mf=_to_float(self.entry_pam_mf.get().strip(), 0.0),
            pam_md=_to_float(self.entry_pam_md.get().strip(), 0.0),
            t_att=_to_float(self.entry_t_att.get().strip(), 0.0) if hasattr(self, "entry_t_att") else 0.0,
            vol_cap_pct=(_editor_label_to_vol_cap_pct(self.combo_vol_cap.get()) if hasattr(self, "combo_vol_cap") else 100.0),
        )


class SessionCreatorDialog(ctk.CTkToplevel):
    """Plugin dialog to create or edit sessions via form or raw S-Expression text (.essound / .alass2)."""

    def __init__(
        self,
        master: "EStimPlayerApp",
        base_session: Optional[SessionConfig] = None,
        initial_track_idx: int = 0,
    ):
        super().__init__(master=master)
        self.player_app = master
        self.session = base_session if base_session is not None else getattr(master, "session", None)
        self.gate_allass2_smrtstim4 = bool(
            getattr(master, "gate_allass2_smrtstim4", False)
            or globals().get("_ACTIVE_GATE_ALLASS2_SMRTSTIM4", False)
        )
        self.lang = master.language if master.language in VALID_LANGUAGES else "en"
        init_w = max(740, _to_int(getattr(master, "creator_width", 860), 860))
        init_h = max(520, _to_int(getattr(master, "creator_height", 620), 620))
        self.title(self._t("creator_title"))
        self.geometry(f"{init_w}x{init_h}")
        self.minsize(740, 520)
        self.transient(master)
        self.grab_set()
        self.bind("<Configure>", lambda e: self.lbl_info.configure(wraplength=max(260, e.width - 32)) if getattr(self, "lbl_info", None) is not None else None)
        self.protocol("WM_DELETE_WINDOW", self._on_close)

        self._tracks: List[TrackConfig] = self._init_tracks(base_session)
        self._selected_idx: int = 0
        self._track_buttons: List[ctk.CTkButton] = []
        self._last_tab: str = ""

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        meta_frame = ctk.CTkFrame(self)
        meta_frame.grid(row=0, column=0, padx=14, pady=(12, 6), sticky="ew")
        meta_frame.grid_columnconfigure((1, 3), weight=1)

        ctk.CTkLabel(meta_frame, text=self._t("creator_session_name")).grid(
            row=0, column=0, padx=(10, 4), pady=8, sticky="w"
        )
        self.entry_session_name = ctk.CTkEntry(meta_frame)
        self.entry_session_name.insert(0, base_session.name if base_session else "Custom Session")
        self.entry_session_name.grid(row=0, column=1, padx=(4, 12), pady=8, sticky="ew")

        ctk.CTkLabel(meta_frame, text=self._t("creator_creator")).grid(
            row=0, column=2, padx=(6, 4), pady=8, sticky="w"
        )
        self.entry_creator = ctk.CTkEntry(meta_frame, width=160)
        self.entry_creator.insert(0, base_session.creator if (base_session and base_session.creator) else "SmartStim")
        self.entry_creator.grid(row=0, column=3, padx=(4, 10), pady=8, sticky="ew")

        if not hasattr(self, "var_raw_default_gate"):
            self.var_raw_default_gate = ctk.BooleanVar(value=False)
        self.switch_editor_gate_top = ctk.CTkSwitch(
            meta_frame,
            text="Gate 0.1 / 0.0 (ohne t_on/t_off)" if self.lang == "de" else "Gate 0.1 / 0.0 (no t_on/t_off)",
            variable=self.var_raw_default_gate,
            command=self._on_toggle_raw_default_gate,
        )
        self.switch_editor_gate_top.grid(row=0, column=4, padx=(6, 12), pady=8, sticky="w")

        self.tab_form_label = "Formular" if self.lang == "de" else "Form"
        self.tab_raw_label = "Raw S-Expression"

        self.tabs = ctk.CTkTabview(self, command=self._on_tab_changed)
        self.tabs.grid(row=1, column=0, padx=14, pady=6, sticky="nsew")
        self.after(50, lambda: _ctk6_sync_dark_panels(self))
        tab_form = self.tabs.add(self.tab_form_label)
        tab_raw = self.tabs.add(self.tab_raw_label)
        self._last_tab = self.tab_form_label

        tab_form.grid_columnconfigure(1, weight=1)
        tab_form.grid_rowconfigure(0, weight=1)

        left_pane = ctk.CTkFrame(tab_form, width=230)
        left_pane.grid(row=0, column=0, padx=(4, 6), pady=4, sticky="nsew")
        left_pane.grid_rowconfigure(1, weight=1)

        ctk.CTkLabel(left_pane, text=self._t("creator_tracks"), font=ctk.CTkFont(size=13, weight="bold")).grid(
            row=0, column=0, padx=8, pady=(8, 4), sticky="w"
        )
        self.track_scroll = ctk.CTkScrollableFrame(left_pane, width=205)
        self.track_scroll.grid(row=1, column=0, padx=8, pady=4, sticky="nsew")

        t_btn_bar = ctk.CTkFrame(left_pane, fg_color="transparent")
        t_btn_bar.grid(row=2, column=0, padx=8, pady=(4, 4), sticky="ew")
        t_btn_bar.grid_columnconfigure((0, 1, 2), weight=1)
        ctk.CTkButton(t_btn_bar, text=self._t("creator_add_track"), command=self._add_track).grid(
            row=0, column=0, padx=(0, 2), sticky="ew"
        )
        ctk.CTkButton(t_btn_bar, text=self._t("creator_dup_track"), command=self._duplicate_track).grid(
            row=0, column=1, padx=2, sticky="ew"
        )
        ctk.CTkButton(t_btn_bar, text=self._t("creator_del_track"), command=self._delete_track).grid(
            row=0, column=2, padx=(2, 0), sticky="ew"
        )

        ctk.CTkButton(
            left_pane,
            text="Track als .json" if self.lang == "de" else "Track as .json",
            command=self._export_selected_track_json,
        ).grid(row=3, column=0, padx=8, pady=(0, 8), sticky="ew")

        right_pane = ctk.CTkScrollableFrame(tab_form)
        right_pane.grid(row=0, column=1, padx=(6, 4), pady=4, sticky="nsew")
        right_pane.grid_columnconfigure((1, 3, 5), weight=1)

        ctk.CTkLabel(right_pane, text=self._t("creator_track_name")).grid(
            row=0, column=0, padx=(8, 4), pady=6, sticky="w"
        )
        self.entry_track_name = ctk.CTkEntry(right_pane)
        self.entry_track_name.grid(row=0, column=1, padx=(4, 8), pady=6, sticky="ew")

        ctk.CTkLabel(right_pane, text=self._t("creator_track_time")).grid(
            row=0, column=2, padx=(6, 4), pady=6, sticky="w"
        )
        self.entry_track_time = ctk.CTkEntry(right_pane, width=80)
        self.entry_track_time.grid(row=0, column=3, padx=(4, 8), pady=6, sticky="ew")

        ctk.CTkLabel(right_pane, text=self._t("creator_track_num")).grid(
            row=0, column=4, padx=(6, 4), pady=6, sticky="w"
        )
        self.entry_track_num = ctk.CTkEntry(right_pane, width=65)
        self.entry_track_num.grid(row=0, column=5, padx=(4, 8), pady=6, sticky="ew")

        self.card_ch0 = _ChannelEditorCard(right_pane, self._t("creator_ch0"), self.lang)
        self.card_ch0.grid(row=1, column=0, columnspan=6, padx=6, pady=6, sticky="ew")

        self.card_ch1 = _ChannelEditorCard(right_pane, self._t("creator_ch1"), self.lang)
        self.card_ch0._on_vol_cap_change = lambda _card, val: self._apply_live_vol_cap(0, val)
        self.card_ch1._on_vol_cap_change = lambda _card, val: self._apply_live_vol_cap(1, val)
        self.card_ch1.grid(row=2, column=0, columnspan=6, padx=6, pady=6, sticky="ew")

        ctk.CTkButton(
            right_pane,
            text=self._t("creator_apply_wave_all"),
            command=self._apply_waveform_to_all_tracks,
        ).grid(row=3, column=0, columnspan=6, padx=6, pady=(4, 8), sticky="ew")

        tab_raw.grid_columnconfigure(0, weight=1)
        tab_raw.grid_rowconfigure(1, weight=1)

        raw_toolbar = ctk.CTkFrame(tab_raw, fg_color="transparent")
        raw_toolbar.grid(row=0, column=0, padx=4, pady=(2, 6), sticky="ew")
        ctk.CTkButton(
            raw_toolbar,
            text="Aus Formular erzeugen" if self.lang == "de" else "Generate from Form",
            command=self._sync_form_to_raw,
        ).pack(side="left", padx=(0, 6))
        ctk.CTkButton(
            raw_toolbar,
            text="In Formular übernehmen" if self.lang == "de" else "Apply to Form",
            command=self._sync_raw_to_form,
        ).pack(side="left", padx=6)
        ctk.CTkButton(
            raw_toolbar,
            text="Syntax prüfen" if self.lang == "de" else "Check Syntax",
            command=self._validate_raw_ui,
        ).pack(side="left", padx=6)

        self.raw_textbox = ctk.CTkTextbox(tab_raw, font=ctk.CTkFont(family="Consolas", size=12))
        self.raw_textbox.grid(row=1, column=0, padx=4, pady=(0, 4), sticky="nsew")
        self._attach_raw_context_menu(self.raw_textbox)

        footer = ctk.CTkFrame(self)
        footer.grid(row=2, column=0, padx=14, pady=(6, 12), sticky="ew")
        footer.grid_columnconfigure(0, weight=1)

        self.lbl_err = ctk.CTkLabel(footer, text="", text_color="#e5484d", anchor="w")
        self.lbl_err.grid(row=0, column=0, padx=10, pady=8, sticky="ew")

        ctk.CTkButton(footer, text=self._t("creator_apply_only"), command=self._apply_to_player).grid(
            row=0, column=1, padx=6, pady=8
        )

        ctk.CTkButton(footer, text=self._t("creator_save_load"), command=self._save_and_load).grid(
            row=0, column=2, padx=(6, 10), pady=8
        )

        self._strip_default_gate_from_tracks(self._tracks)
        self._rebuild_track_list()
        start_idx = 0
        if self._tracks:
            start_idx = max(0, min(_to_int(initial_track_idx, 0), len(self._tracks) - 1))
        self._load_track_to_form(start_idx)
        if start_idx > 0 and start_idx < len(self._track_buttons):
            def _scroll_to_start():
                try:
                    self.track_scroll.update_idletasks()
                    canvas = getattr(self.track_scroll, "_parent_canvas", None)
                    if canvas is not None:
                        canvas.yview_moveto(start_idx / max(1, len(self._track_buttons)))
                except Exception:
                    pass
            self.after(0, _scroll_to_start)
        self._sync_form_to_raw()

    def _t(self, key: str, **kwargs) -> str:
        return tr_text(self.lang, key, **kwargs)

    def _apply_waveform_to_all_tracks(self):
        self._store_form_to_track(self._selected_idx)
        wave_ch0 = self.card_ch0.get_wave_key()
        lfo_ch0 = self.card_ch0.get_lfo_wave_key()
        wave_ch1 = self.card_ch1.get_wave_key()
        lfo_ch1 = self.card_ch1.get_lfo_wave_key()
        for tr in self._tracks:
            while len(tr.subtracks) < 2:
                tr.subtracks.append(
                    SubtrackConfig(
                        index=len(tr.subtracks),
                        bf=280.0,
                        vol=0.8,
                        wave_type="sine",
                        lfo_wave_type="sine",
                    )
                )
            tr.subtracks[0].wave_type = wave_ch0
            tr.subtracks[0].lfo_wave_type = lfo_ch0
            tr.subtracks[1].wave_type = wave_ch1
            tr.subtracks[1].lfo_wave_type = lfo_ch1
        self.lbl_err.configure(
            text=self._t("creator_wave_applied", count=len(self._tracks)),
            text_color="#2ecc71",
        )

    def _apply_live_vol_cap(self, ch: int, pct: float):
        cap_val = _normalize_vol_cap_pct(pct)
        tracks = getattr(self, "_tracks", None) or []
        idx = getattr(self, "_selected_idx", 0)
        if 0 <= idx < len(tracks):
            tr = tracks[idx]
            subs = getattr(tr, "subtracks", None) or []
            if ch < len(subs):
                subs[ch].vol_cap_pct = cap_val
        for attr in ("master", "parent", "app", "player"):
            owner = getattr(self, attr, None)
            session = getattr(owner, "session", None) if owner is not None else None
            s_tracks = getattr(session, "tracks", None) or []
            if 0 <= idx < len(s_tracks):
                s_subs = getattr(s_tracks[idx], "subtracks", None) or []
                if ch < len(s_subs):
                    s_subs[ch].vol_cap_pct = cap_val
            for clip_attr in ("active_clip", "_active_clip", "current_clip"):
                clip = getattr(owner, clip_attr, None) if owner is not None else None
                c_subs = getattr(getattr(clip, "track", None), "subtracks", None) or []
                if ch < len(c_subs):
                    c_subs[ch].vol_cap_pct = cap_val

    def _save_dialog_size(self):
        try:
            self.update_idletasks()
            w = int(self.winfo_width())
            h = int(self.winfo_height())
        except Exception:
            return
            if hasattr(self, "combo_vol_cap"):
                self.combo_vol_cap.set(_vol_cap_to_editor_label(getattr(st, "vol_cap_pct", 100.0)))
        if w < 560 or h < 440:
            return
        self.player_app.creator_width = w
        self.player_app.creator_height = h
        self.player_app._persist_current_settings()
    def _on_close(self):
        self._save_dialog_size()
        self.destroy()

    @staticmethod
    def _default_track(num: int) -> TrackConfig:
        return TrackConfig(
            index=num,
            name=f"Track-{num}",
            duration=60.0,
            subtracks=[
                SubtrackConfig(
                    index=0,
                    bf=280.0,
                    vol=0.8,
                    wave_type="sine",
                    lfo_wave_type="sine",
                    pam_act=True,
                    pam_mf=0.5,
                    pam_md=50.0,
                ),
                SubtrackConfig(
                    index=1,
                    bf=280.0,
                    vol=0.8,
                    wave_type="sine",
                    lfo_wave_type="sine",
                    bfm_act=True,
                    bfm_mf=0.4,
                    bfm_md=0.1,
                    pam_act=True,
                    pam_mf=0.5,
                    pam_md=50.0,
                ),
            ],
        )

    def _init_tracks(self, base_session: Optional[SessionConfig]) -> List[TrackConfig]:
        if base_session and base_session.tracks and not base_session.is_playlist:
            cloned: List[TrackConfig] = []
            for idx, tr in enumerate(base_session.tracks):
                subs = [SubtrackConfig(**vars(st)) for st in tr.subtracks]
                while len(subs) < 2:
                    subs.append(
                        SubtrackConfig(
                            index=len(subs),
                            bf=280.0,
                            vol=0.5,
                            wave_type="sine",
                            lfo_wave_type="sine",
                        )
                    )
                for st in subs[:2]:
                    st.wave_type = _normalize_wave_type(getattr(st, "wave_type", "sine"), "sine")
                    st.lfo_wave_type = _normalize_wave_type(
                        getattr(st, "lfo_wave_type", st.wave_type), st.wave_type
                    )
                cloned.append(
                    TrackConfig(
                        index=tr.index if tr.index is not None else idx,
                        name=tr.name,
                        duration=max(0.05, _to_float(tr.duration, 60.0)),
                        subtracks=subs[:2],
                    )
                )
            return cloned
        return [self._default_track(0)]

    @staticmethod
    def _merge_preserved_subtrack_fields(old_st, new_st):
        if old_st is None or new_st is None:
            return new_st
        old_vars = vars(old_st) if hasattr(old_st, "__dict__") else {}
        for k, v in old_vars.items():
            if k.startswith("_") or k in ("index", "name", "duration", "subtracks"):
                continue
            if not hasattr(new_st, k):
                setattr(new_st, k, v)
        if hasattr(old_st, "t_att") and hasattr(new_st, "t_att"):
            old_att = getattr(old_st, "t_att", 0.0)
            new_att = getattr(new_st, "t_att", 0.0)
            if (new_att is None or abs(float(new_att)) <= 1e-12) and old_att not in (None, 0, 0.0):
                setattr(new_st, "t_att", old_att)
        if hasattr(new_st, "vol_cap_pct"):
            setattr(new_st, "vol_cap_pct", _normalize_vol_cap_pct(getattr(new_st, "vol_cap_pct", 100.0)))
        return new_st
    def _store_form_to_track(self, idx: int):
        if not (0 <= idx < len(self._tracks)):
            return
        tr = self._tracks[idx]
        old_subs = list(getattr(tr, "subtracks", None) or [])
        tr.name = self.entry_track_name.get().strip() or f"Track-{idx}"
        tr.duration = max(0.05, _to_float(self.entry_track_time.get().strip(), 60.0))
        tr.index = _to_int(self.entry_track_num.get().strip(), idx)
        built = [self.card_ch0.build_subtrack(0), self.card_ch1.build_subtrack(1)]
        merged = []
        for i, st in enumerate(built):
            old_st = old_subs[i] if i < len(old_subs) else None
            merged.append(self._merge_preserved_subtrack_fields(old_st, st))
        # --- GUARD STORE (0.2, 0.2) ---
        import math as _math
        for _i, _st in enumerate(built):
            _ton = getattr(_st, "t_on", None)
            _toff = getattr(_st, "t_off", None)
            try:
                _is_02 = _math.isclose(float(_ton), 0.2, abs_tol=1e-6) and _math.isclose(float(_toff), 0.2, abs_tol=1e-6)
            except (TypeError, ValueError):
                _is_02 = False
            if _is_02 and _i < len(old_subs):
                _old = old_subs[_i]
                setattr(_st, "t_on", getattr(_old, "t_on", None))
                setattr(_st, "t_off", getattr(_old, "t_off", None))
        tr.subtracks = merged

    @staticmethod
    def _strip_default_gate_from_tracks(tracks) -> None:
        def _is_close(val, target, tol=1e-9):
            if val is None or isinstance(val, bool):
                return False
            try:
                return abs(float(val) - target) <= tol
            except (TypeError, ValueError):
                return False

        for tr in tracks or []:
            for st in getattr(tr, "subtracks", None) or []:
                ton = getattr(st, "t_on", None)
                toff = getattr(st, "t_off", None)
                if _is_close(ton, 0.1) and _is_close(toff, 0.0):
                    setattr(st, "t_on", None)
                    setattr(st, "t_off", None)

    def _load_track_to_form(self, idx: int):
        if not (0 <= idx < len(self._tracks)):
            return
        self._selected_idx = idx
        tr = self._tracks[idx]
        self.entry_track_name.delete(0, "end")
        self.entry_track_name.insert(0, tr.name)
        self.entry_track_time.delete(0, "end")
        self.entry_track_time.insert(0, _fmt_num(tr.duration))
        self.entry_track_num.delete(0, "end")
        display_num = tr.index if getattr(tr, "index", 0) and tr.index > 0 else (idx + 1)
        self.entry_track_num.insert(0, str(display_num))
        subs = (
            tr.subtracks
            if len(tr.subtracks) >= 2
            else [
                SubtrackConfig(index=0, bf=280.0, vol=0.8, wave_type="sine", lfo_wave_type="sine"),
                SubtrackConfig(index=1, bf=280.0, vol=0.8, wave_type="sine", lfo_wave_type="sine"),
            ]
        )
        _editor_sess = getattr(self, "session", None) or getattr(getattr(self, "master", None), "session", None)
        _gate_flag = bool(
            getattr(self, "gate_allass2_smrtstim4", False)
            or getattr(getattr(self, "master", None), "gate_allass2_smrtstim4", False)
            or globals().get("_ACTIVE_GATE_ALLASS2_SMRTSTIM4", False)
            or (getattr(self, "var_raw_default_gate", None) and self.var_raw_default_gate.get())
        )
        _gate_hints = (
            getattr(_editor_sess, "source_path", ""),
            getattr(_editor_sess, "format_name", ""),
            getattr(_editor_sess, "name", ""),
            getattr(tr, "audio_path", ""),
            getattr(tr, "name", ""),
        )
        self.card_ch0.load_subtrack(subs[0], gate_enabled=_gate_flag, gate_hints=_gate_hints)
        self.card_ch1.load_subtrack(subs[1], gate_enabled=_gate_flag, gate_hints=_gate_hints)
        self._highlight_selected()

    def _scroll_track_into_view(self, idx: int) -> None:
        if not self.winfo_exists():
            return
        if not (0 <= idx < len(self._track_buttons)):
            return
        scroll = getattr(self, "track_scroll", None)
        canvas = getattr(scroll, "_parent_canvas", None) if scroll is not None else None
        if canvas is None or not canvas.winfo_exists():
            return
        btn = self._track_buttons[idx]
        if not btn.winfo_exists():
            return
        try:
            canvas.update_idletasks()
            bbox = canvas.bbox("all")
            if not bbox:
                return
            _, top_y, _, bottom_y = bbox
            total_h = bottom_y - top_y
            view_h = canvas.winfo_height()
            if total_h <= view_h or view_h <= 1:
                return
            btn_top = btn.winfo_rooty() - canvas.winfo_rooty() + canvas.canvasy(0)
            btn_bottom = btn_top + btn.winfo_height()
            view_top = canvas.canvasy(0)
            view_bottom = view_top + view_h
            if btn_top < view_top:
                target_frac = max(0.0, (btn_top - top_y - 8) / total_h)
                canvas.yview_moveto(target_frac)
            elif btn_bottom > view_bottom:
                target_frac = max(0.0, min(1.0, (btn_bottom - view_h - top_y + 8) / total_h))
                canvas.yview_moveto(target_frac)
        except Exception:
            pass


    def _is_de_lang(self) -> bool:
        try:
            lang = str(
                getattr(self, "lang", "")
                or getattr(getattr(self, "parent", None), "lang", "")
                or ""
            ).lower()
            return lang.startswith("de") or "deutsch" in lang
        except Exception:
            return True

    def _attach_raw_context_menu(self, widget) -> None:
        if widget is None:
            return
        textbox = getattr(widget, "_textbox", widget)
        try:
            textbox.configure(undo=True)
        except Exception:
            pass

        menu = tk.Menu(self, tearoff=0)
        toplevel = self.winfo_toplevel()
        dismiss_bindings = []

        def _hide_menu(_event=None) -> None:
            try:
                menu.unpost()
            except Exception:
                pass
            for target, seq, funcid in dismiss_bindings:
                try:
                    if target.winfo_exists():
                        target.unbind(seq, funcid)
                except Exception:
                    pass
            dismiss_bindings.clear()

        def _has_selection() -> bool:
            try:
                return bool(textbox.tag_ranges("sel"))
            except Exception:
                return False

        def _can_undo() -> bool:
            try:
                return bool(int(textbox.tk.call(textbox._w, "edit", "canundo")))
            except Exception:
                return False

        def _undo() -> str:
            try:
                textbox.event_generate("<<Undo>>")
            except Exception:
                pass
            _hide_menu()
            return "break"

        def _cut() -> str:
            try:
                textbox.event_generate("<<Cut>>")
            except Exception:
                pass
            _hide_menu()
            return "break"

        def _copy() -> str:
            try:
                textbox.event_generate("<<Copy>>")
            except Exception:
                pass
            _hide_menu()
            return "break"

        def _paste() -> str:
            try:
                textbox.event_generate("<<Paste>>")
            except Exception:
                pass
            _hide_menu()
            return "break"

        def _delete() -> str:
            try:
                if _has_selection():
                    textbox.delete("sel.first", "sel.last")
            except Exception:
                pass
            _hide_menu()
            return "break"

        def _on_outside_click(event) -> None:
            if event.widget is menu:
                return
            _hide_menu()

        def _open_in_new_editor_window() -> str:
            initial_text = ""
            try:
                initial_text = toplevel.clipboard_get()
            except Exception:
                initial_text = ""

            if not initial_text:
                try:
                    if _has_selection():
                        initial_text = textbox.get("sel.first", "sel.last")
                    else:
                        initial_text = textbox.get("1.0", "end-1c")
                except Exception:
                    initial_text = ""

            win = ctk.CTkToplevel(toplevel)
            _win_is_de = self._is_de_lang()
            win.title("Raw S-Expression Editor" if not _win_is_de else "Raw S-Expression-Editor")
            win.geometry("820x580")
            try:
                win.transient(toplevel)
            except Exception:
                pass

            win.grid_columnconfigure(0, weight=1)
            win.grid_rowconfigure(0, weight=1)

            editor = ctk.CTkTextbox(win, font=ctk.CTkFont(family="Consolas", size=12))
            editor.grid(row=0, column=0, padx=10, pady=(10, 6), sticky="nsew")

            editor_inner = getattr(editor, "_textbox", editor)
            try:
                editor_inner.configure(undo=True)
            except Exception:
                pass

            if initial_text:
                editor.insert("1.0", initial_text)
                try:
                    editor_inner.edit_reset()
                except Exception:
                    pass

            self._attach_raw_context_menu(editor)

            bar = ctk.CTkFrame(win, fg_color="transparent")
            bar.grid(row=1, column=0, padx=10, pady=(0, 10), sticky="ew")
            bar.grid_columnconfigure(3, weight=1)

            status_lbl = ctk.CTkLabel(bar, text="", anchor="w", justify="left", wraplength=360)
            status_lbl.grid(row=0, column=3, padx=(10, 0), sticky="ew")

            _last_wrap = [360]
            def _update_status_wrap(_event=None) -> None:
                try:
                    bar.update_idletasks()
                    used_w = sum(
                        w.winfo_width() for w in bar.grid_slaves(row=0)
                        if w is not status_lbl
                    )
                    avail = max(180, bar.winfo_width() - used_w - 24)
                    if abs(avail - _last_wrap[0]) > 8:
                        _last_wrap[0] = avail
                        status_lbl.configure(wraplength=avail)
                except Exception:
                    pass

            bar.bind("<Configure>", _update_status_wrap, add="+")

            def _is_de() -> bool:
                return self._is_de_lang()

            def _validate_editor() -> bool:
                raw_txt = editor.get("1.0", "end").strip()
                is_de = _is_de()
                if not raw_txt:
                    msg = "S-Expression-Text ist leer." if is_de else "S-expression text is empty."
                    status_lbl.configure(text=msg)
                    return False
                bracket_err = self._validate_sexp_brackets(raw_txt, is_de)
                if bracket_err:
                    status_lbl.configure(text=bracket_err)
                    return False
                try:
                    forms = _parse_sexp_forms(_tokenize_sexp(raw_txt))
                except Exception as exc:
                    status_lbl.configure(text=str(exc))
                    return False
                if not forms:
                    msg = "Keine gültigen S-Expression-Blöcke gefunden." if is_de else "No valid S-expression forms found."
                    status_lbl.configure(text=msg)
                    return False
                param_err = self._validate_sexp_parameters(forms)
                if param_err:
                    status_lbl.configure(text=param_err)
                    return False
                status_lbl.configure(text="Syntax OK" if is_de else "Syntax OK")
                return True

            def _load_into_player() -> None:
                if not _validate_editor():
                    return
                raw_txt = editor.get("1.0", "end").strip()
                self.raw_textbox.delete("1.0", "end")
                self.raw_textbox.insert("1.0", raw_txt)
                try:
                    getattr(self.raw_textbox, "_textbox", self.raw_textbox).edit_reset()
                except Exception:
                    pass
                sess = None
                try:
                    sess = self._parse_raw_text_to_session()
                except Exception:
                    sess = None
                if sess is not None:
                    for cb_name in ("on_session_created", "apply_session", "load_session_config", "set_session"):
                        target = getattr(self, cb_name, None) or getattr(getattr(self, "parent", None), cb_name, None)
                        if callable(target):
                            try:
                                target(sess)
                                break
                            except Exception:
                                pass
                try:
                    self._sync_raw_to_form()
                except Exception:
                    pass
                status_lbl.configure(
                    text="In Player übernommen." if _is_de() else "Loaded into player."
                )

            def _save_essound() -> None:
                from pathlib import Path
                from tkinter import filedialog

                if not _validate_editor():
                    return

                is_de = _is_de()
                path = filedialog.asksaveasfilename(
                    parent=win,
                    title="Session als .essound speichern" if is_de else "Save session as .essound",
                    defaultextension=".essound",
                    filetypes=[
                        ("E-Stim Session (.essound)", "*.essound"),
                        ("Alle Dateien" if is_de else "All files", "*.*"),
                    ],
                )
                if not path:
                    return

                target_path = Path(path)
                if target_path.suffix.lower() != ".essound":
                    target_path = Path(f"{path}.essound")

                raw_txt = editor.get("1.0", "end").strip() + "\n"
                sess = None
                old_txt = None
                try:
                    old_txt = self.raw_textbox.get("1.0", "end")
                    self.raw_textbox.delete("1.0", "end")
                    self.raw_textbox.insert("1.0", raw_txt)
                    sess = self._parse_raw_text_to_session()
                except Exception:
                    sess = None
                finally:
                    if old_txt is not None:
                        try:
                            self.raw_textbox.delete("1.0", "end")
                            self.raw_textbox.insert("1.0", old_txt)
                            getattr(self.raw_textbox, "_textbox", self.raw_textbox).edit_reset()
                        except Exception:
                            pass

                saved = False
                last_err = None
                saver = globals().get("save_sexp_session")
                if sess is not None and callable(saver):
                    try:
                        saver(target_path, sess)
                        saved = True
                    except Exception as exc:
                        last_err = exc

                if not saved:
                    try:
                        target_path.write_text(raw_txt, encoding="utf-8")
                        saved = True
                    except Exception as exc:
                        last_err = exc

                if saved:
                    status_lbl.configure(
                        text=f"Gespeichert: {target_path.name}" if is_de else f"Saved: {target_path.name}"
                    )
                else:
                    detail = str(last_err) if last_err else ("Unbekannter Schreibfehler" if is_de else "Unknown write error")
                    status_lbl.configure(
                        text=f"Speicherfehler: {detail}" if is_de else f"Save error: {detail}"
                    )

            ctk.CTkButton(
                bar,
                text="Syntax prüfen" if _is_de() else "Check syntax",
                command=_validate_editor,
            ).grid(row=0, column=0, padx=(0, 6))
            ctk.CTkButton(
                bar,
                text="In Player laden" if _is_de() else "Load into player",
                command=_load_into_player,
            ).grid(row=0, column=1, padx=(0, 6))
            ctk.CTkButton(
                bar,
                text="Als .essound speichern" if _is_de() else "Save as .essound",
                command=_save_essound,
            ).grid(row=0, column=2)

            try:
                editor_inner.focus_set()
            except Exception:
                pass

            _hide_menu()
            return "break"

        def _popup(event) -> str:
            def _set_entry_state(handler, state_val) -> None:
                try:
                    end_idx = menu.index("end")
                    if end_idx is None:
                        return
                    target_cmd = str(handler)
                    for idx in range(end_idx + 1):
                        if menu.entrytype(idx) == "command" and menu.entrycget(idx, "command") == target_cmd:
                            menu.entryconfigure(idx, state=state_val)
                            return
                except Exception:
                    pass

            _hide_menu()
            textbox.focus_set()
            has_sel = _has_selection()
            sel_state = "normal" if has_sel else "disabled"
            undo_state = "normal" if _can_undo() else "disabled"
            try:
                is_de = self._is_de_lang()
                label_map = {
                    str(_undo): "Rückgängig" if is_de else "Undo",
                    str(_cut): "Ausschneiden" if is_de else "Cut",
                    str(_copy): "Kopieren" if is_de else "Copy",
                    str(_paste): "Einfügen" if is_de else "Paste",
                    str(_delete): "Löschen" if is_de else "Delete",
                    str(_open_in_new_editor_window): "In neues Editor-Fenster einfügen" if is_de else "Paste into new editor window",
                }
                end_idx = menu.index("end")
                if end_idx is not None:
                    for idx in range(end_idx + 1):
                        cmd = menu.entrycget(idx, "command")
                        if cmd in label_map:
                            menu.entryconfigure(idx, label=label_map[cmd])
            except Exception:
                pass
            _set_entry_state(_cut, sel_state)
            _set_entry_state(_copy, sel_state)
            _set_entry_state(_delete, sel_state)

            menu.tk_popup(event.x_root, event.y_root)

            for target, seq, cb in (
                (toplevel, "<Button-1>", _on_outside_click),
                (toplevel, "<Button-3>", _on_outside_click),
                (toplevel, "<Escape>", _hide_menu),
                (menu, "<FocusOut>", _hide_menu),
            ):
                try:
                    funcid = target.bind(seq, cb, add="+")
                    dismiss_bindings.append((target, seq, funcid))
                except Exception:
                    pass
            return "break"

        menu.add_command(label="Rückgängig" if self._is_de_lang() else "Undo" if self._is_de_lang() else "Undo", command=_undo)
        menu.add_separator()
        menu.add_command(label="Ausschneiden" if self._is_de_lang() else "Cut" if self._is_de_lang() else "Cut", command=_cut)
        menu.add_command(label="Kopieren" if self._is_de_lang() else "Copy" if self._is_de_lang() else "Copy", command=_copy)
        menu.add_command(label="Einfügen" if self._is_de_lang() else "Paste" if self._is_de_lang() else "Paste", command=_paste)
        menu.add_command(
            label="In neues Editor-Fenster einfügen" if self._is_de_lang() else "Paste into new editor window",
            command=_open_in_new_editor_window,
        )
        menu.add_separator()
        menu.add_command(label="Löschen" if self._is_de_lang() else "Delete" if self._is_de_lang() else "Delete", command=_delete)

        for seq in ("<Button-3>", "<Button-2>"):
            for target in (textbox, widget):
                try:
                    target.bind(seq, _popup, add="+")
                except Exception:
                    pass
    def _highlight_selected(self):
        for i, btn in enumerate(self._track_buttons):
            btn.configure(fg_color=("#1f6aa5", "#1f6aa5") if i == self._selected_idx else ("gray75", "gray25"))
        if 0 <= self._selected_idx < len(self._track_buttons) and hasattr(self, "after_idle"):
            idx = self._selected_idx
            self.after_idle(lambda i=idx: self._scroll_track_into_view(i))

    def _rebuild_track_list(self):
        for b in self._track_buttons:
            b.destroy()
        self._track_buttons.clear()
        for i, tr in enumerate(self._tracks):
            btn = ctk.CTkButton(
                self.track_scroll,
                text=f"{i + 1:02d} | {tr.name} ({_fmt_num(tr.duration)}s)",
                anchor="w",
                fg_color=("gray75", "gray25"),
                command=lambda idx=i: self._select_track(idx),
            )
            btn.pack(fill="x", padx=3, pady=2)
            self._track_buttons.append(btn)
        self._highlight_selected()

    def _select_track(self, idx: int):
        self._store_form_to_track(self._selected_idx)
        self._rebuild_track_list()
        self._load_track_to_form(idx)

    def _add_track(self):
        self._store_form_to_track(self._selected_idx)
        next_num = len(self._tracks)
        self._tracks.append(self._default_track(next_num))
        self._rebuild_track_list()
        self._load_track_to_form(len(self._tracks) - 1)

    def _duplicate_track(self):
        self._store_form_to_track(self._selected_idx)
        src = self._tracks[self._selected_idx]
        next_num = len(self._tracks)
        copy_tr = TrackConfig(
            index=next_num,
            name=f"{src.name} Copy",
            duration=src.duration,
            subtracks=[SubtrackConfig(**vars(st)) for st in src.subtracks],
        )
        self._tracks.append(copy_tr)
        self._rebuild_track_list()
        self._load_track_to_form(len(self._tracks) - 1)

    def _delete_track(self):
        if len(self._tracks) <= 1:
            return
        self._tracks.pop(self._selected_idx)
        next_idx = min(self._selected_idx, len(self._tracks) - 1)
        self._rebuild_track_list()
        self._load_track_to_form(next_idx)

    def _has_active_form_focus(self) -> bool:
        try:
            focused = self.focus_get()
        except Exception:
            return False
        w = focused
        while w is not None:
            if w is self:
                return True
            w = getattr(w, "master", None)
        return False

    def sync_selected_track_index(self, track_idx: int) -> None:
        if not self.winfo_exists():
            return
        tracks = getattr(self, "_tracks", None) or []
        if not tracks:
            return
        idx = max(0, min(len(tracks) - 1, _to_int(track_idx, 0)))
        prev_idx = getattr(self, "_selected_idx", -1)
        self._selected_idx = idx
        if hasattr(self, "_highlight_selected"):
            self._highlight_selected()
        if getattr(self, "_dirty", False) or self._has_active_form_focus():
            return
        if prev_idx != idx and hasattr(self, "_load_track_to_form"):
            self._load_track_to_form(idx)

    def _export_selected_track_json(self):
        if not (0 <= self._selected_idx < len(self._tracks)):
            return
        self._store_form_to_track(self._selected_idx)
        tr = self._tracks[self._selected_idx]
        s_name = self.entry_session_name.get().strip() or "Custom Session"
        creator = self.entry_creator.get().strip() or "SmartStim"
        start_dir = self.player_app.last_dir if os.path.isdir(self.player_app.last_dir) else os.path.expanduser("~")
        default_name = f"{self._selected_idx:02d}_{sanitize_filename(tr.name)}.json"
        target = filedialog.asksaveasfilename(
            parent=self,
            title="Track als .json speichern" if self.lang == "de" else "Save Track as .json",
            initialdir=start_dir,
            initialfile=default_name,
            defaultextension=".json",
            filetypes=[("JSON Session / Track", "*.json"), (self._t("filter_all_files"), "*.*")],
        )
        if not target:
            return
        saved_fp = save_track_json(
            target,
            tr,
            session_name=s_name,
            creator=creator,
        )
        self.player_app.last_dir = os.path.dirname(saved_fp)
        self.player_app._persist_current_settings()
        self.lbl_err.configure(
            text=(
                f"Track gespeichert: {os.path.basename(saved_fp)}"
                if self.lang == "de"
                else f"Track saved: {os.path.basename(saved_fp)}"
            ),
            text_color="#2ecc71",
        )

    def _collect_form_session(self) -> Optional[SessionConfig]:
        self._store_form_to_track(self._selected_idx)
        s_name = self.entry_session_name.get().strip()
        if not s_name:
            self.lbl_err.configure(text=self._t("creator_err_name"), text_color="#e5484d")
            return None
        self.lbl_err.configure(text="")
        now_str = datetime.datetime.now().strftime("%d/%m/%Y %I:%M:%S %p")
        return SessionConfig(
            name=s_name,
            channels=2,
            tracks=[
                TrackConfig(
                    index=tr.index,
                    name=tr.name,
                    duration=max(0.05, _to_float(tr.duration, 1.0)),
                    subtracks=[SubtrackConfig(**vars(st)) for st in tr.subtracks],
                )
                for tr in self._tracks
            ],
            is_playlist=False,
            creator=self.entry_creator.get().strip() or "SmartStim",
            creation=now_str,
            modification=now_str,
            meter_scale=ALASS2_METER_SCALE,
        )


    def _apply_editor_default_gate(self, sess, enabled: bool, default_ton: float = 0.1, default_toff: float = 0.0):
        if not enabled or sess is None:
            return sess
        try:
            out = copy.deepcopy(sess)
        except Exception:
            out = sess

        def _is_missing_or_zero(val) -> bool:
            if val is None:
                return True
            s = str(val).strip().lower()
            if s in ("", "none", "null", "nan"):
                return True
            try:
                return float(s.replace(",", ".")) <= 0.0
            except Exception:
                return False

        tracks = getattr(out, "tracks", None)
        if tracks is None and isinstance(out, dict):
            tracks = out.get("tracks", [])

        for tr in tracks or []:
            subtracks = getattr(tr, "subtracks", None)
            if subtracks is None and isinstance(tr, dict):
                subtracks = tr.get("subtracks", [])
            for st in subtracks or []:
                if isinstance(st, dict):
                    if _is_missing_or_zero(st.get("t_on", None)):
                        st["t_on"] = float(default_ton)
                    if _is_missing_or_zero(st.get("t_off", None)):
                        st["t_off"] = float(default_toff)
                else:
                    if _is_missing_or_zero(getattr(st, "t_on", None)):
                        setattr(st, "t_on", float(default_ton))
                    if _is_missing_or_zero(getattr(st, "t_off", None)):
                        setattr(st, "t_off", float(default_toff))
        return out

    def _capture_scroll_state(self):
        state = {}
        raw_tb = getattr(self, "raw_textbox", None)
        if raw_tb is not None:
            try:
                state["raw"] = float(raw_tb.yview()[0])
            except Exception:
                pass
        for attr in ("track_scroll", "form_scroll", "editor_scroll", "form_scrollable"):
            widget = getattr(self, attr, None)
            if widget is not None:
                canvas = getattr(widget, "_parent_canvas", None) or getattr(widget, "canvas", None)
                if canvas is not None:
                    try:
                        state[attr] = float(canvas.yview()[0])
                    except Exception:
                        pass
        return state

    def _restore_scroll_state(self, state: dict):
        if not state:
            return
        def _apply():
            raw_tb = getattr(self, "raw_textbox", None)
            if raw_tb is not None and "raw" in state:
                try:
                    raw_tb.yview_moveto(state["raw"])
                except Exception:
                    pass
            for attr, frac in state.items():
                if attr == "raw":
                    continue
                widget = getattr(self, attr, None)
                canvas = getattr(widget, "_parent_canvas", None) or getattr(widget, "canvas", None)
                if canvas is not None:
                    try:
                        canvas.yview_moveto(frac)
                    except Exception:
                        pass
        after_fn = getattr(self, "after_idle", None)
        if callable(after_fn):
            after_fn(_apply)
        else:
            _apply()

    def _sync_form_to_raw(self):
        sess = self._collect_form_session()
        if sess is None:
            return
        _editor_sess = getattr(self, "session", None) or getattr(getattr(self, "master", None), "session", None)
        _gate_flag = bool(
            getattr(self, "gate_allass2_smrtstim4", False)
            or getattr(getattr(self, "master", None), "gate_allass2_smrtstim4", False)
            or globals().get("_ACTIVE_GATE_ALLASS2_SMRTSTIM4", False)
        )
        if _gate_flag:
            for tr in sess.tracks:
                _gate_hints = (
                    getattr(_editor_sess, "source_path", ""),
                    getattr(_editor_sess, "format_name", ""),
                    getattr(_editor_sess, "name", ""),
                    getattr(tr, "audio_path", ""),
                    getattr(tr, "name", ""),
                )
        _raw_gate_on = bool(getattr(self, "var_raw_default_gate", None) and self.var_raw_default_gate.get())
        _raw_sess = self._apply_editor_default_gate(sess, _raw_gate_on, 0.1, 0.0)
        sexp_str = format_sexp_session(_raw_sess)
        _raw_scroll_state = self._capture_scroll_state()
        self.raw_textbox.delete("1.0", "end")
        self.raw_textbox.insert("1.0", sexp_str)
        try:
            getattr(self.raw_textbox, "_textbox", self.raw_textbox).edit_reset()
        except Exception:
            pass
        self.lbl_err.configure(text="")
        self._restore_scroll_state(_raw_scroll_state)

    @staticmethod
    def _validate_sexp_brackets(raw_txt: str, is_de: bool) -> Optional[str]:
        in_str = False
        escape = False
        stack = []
        line = 1
        col = 0
        for ch in raw_txt:
            if ch == "\n":
                line += 1
                col = 0
                escape = False
                continue
            col += 1
            if in_str:
                if escape:
                    escape = False
                elif ch == "\\":
                    escape = True
                elif ch == '"':
                    in_str = False
                continue
            if ch == '"':
                in_str = True
            elif ch == "(":
                stack.append((line, col))
            elif ch == ")":
                if not stack:
                    return (
                        f"Unerwartete schließende Klammer ')' in Zeile {line}, Spalte {col}."
                        if is_de
                        else f"Unexpected closing parenthesis ')' at line {line}, column {col}."
                    )
                stack.pop()
        if in_str:
            return (
                "Nicht geschlossene Zeichenkette ('\"') in der S-Expression."
                if is_de
                else "Unterminated string literal ('\"') in S-expression."
            )
        if stack:
            l0, c0 = stack[-1]
            return (
                f"Nicht geschlossene Klammer '(' ab Zeile {l0}, Spalte {c0}."
                if is_de
                else f"Unclosed parenthesis '(' opened at line {l0}, column {c0}."
            )
        return None

    def _on_toggle_raw_default_gate(self):
        enabled = bool(getattr(self, "var_raw_default_gate", None) and self.var_raw_default_gate.get())
        _toggle_scroll_state = self._capture_scroll_state()
        tracks = getattr(self, "_tracks", None) or []

        if enabled:
            snap = {}
            for ti, tr in enumerate(tracks):
                subs = getattr(tr, "subtracks", None) or []
                for si, st in enumerate(subs):
                    prev_on = getattr(st, "t_on", None)
                    prev_off = getattr(st, "t_off", None)
                    snap[(ti, si)] = (prev_on, prev_off)
                    if prev_on is None or str(prev_on).strip() == "":
                        setattr(st, "t_on", 0.1)
                    if prev_off is None or str(prev_off).strip() == "":
                        setattr(st, "t_off", 0.0)
            self._gate_prev_snapshot = snap
        else:
            snap = getattr(self, "_gate_prev_snapshot", None)
            for ti, tr in enumerate(tracks):
                subs = getattr(tr, "subtracks", None) or []
                for si, st in enumerate(subs):
                    if isinstance(snap, dict) and (ti, si) in snap:
                        prev_on, prev_off = snap[(ti, si)]
                        setattr(st, "t_on", prev_on)
                        setattr(st, "t_off", prev_off)
                    else:
                        if getattr(st, "t_on", None) == 0.1:
                            setattr(st, "t_on", None)
                        if getattr(st, "t_off", None) == 0.0:
                            setattr(st, "t_off", None)
            self._gate_prev_snapshot = None


        t_idx = getattr(self, "_selected_idx", None)
        if t_idx is None:
            t_idx = getattr(self, "current_track_idx", 0) or 0
        if 0 <= t_idx < len(tracks):
            subs = getattr(tracks[t_idx], "subtracks", None) or []
            for ch_idx, card_name in enumerate(("card_ch0", "card_ch1")):
                card = getattr(self, card_name, None)
                if card is not None and ch_idx < len(subs) and hasattr(card, "load_subtrack"):
                    try:
                        card.load_subtrack(subs[ch_idx], gate_enabled=enabled)
                    except TypeError:
                        try:
                            card.load_subtrack(subs[ch_idx])
                        except Exception:
                            pass
                    except Exception:
                        pass

        _sel = getattr(self, "_selected_idx", None)
        _cur = getattr(self, "current_track_idx", None)
        if 0 <= t_idx < len(tracks):
            _subs = getattr(tracks[t_idx], "subtracks", None) or []
            for _ch_idx, _card_name in enumerate(("card_ch0", "card_ch1")):
                _card = getattr(self, _card_name, None)
                if _card is not None and _ch_idx < len(_subs):
                    _st = _subs[_ch_idx]
                    _ton = getattr(_card, "entry_ton", None)
                    _toff = getattr(_card, "entry_toff", None)
                    try:
                        _tv_on = _ton.get().strip() if _ton is not None else ""
                        _tv_off = _toff.get().strip() if _toff is not None else ""
                        if _tv_on == "0.2" and _tv_off == "0.2" and not (getattr(_st, "t_on", None) == 0.2 and getattr(_st, "t_off", None) == 0.2):
                            _card.load_subtrack(_st, gate_enabled=enabled)
                    except Exception:
                        pass

        if hasattr(self, "_sync_form_to_raw"):
            self._sync_form_to_raw()
        self._restore_scroll_state(_toggle_scroll_state)

    def _parse_strict_number(self, val: Any, key_name: str, is_de: bool) -> float:
        if isinstance(val, bool) or val is None:
            raise ValueError(f"Ungültiger Wert für {key_name}." if is_de else f"Invalid value for {key_name}.")
        s = str(val).strip().replace(",", ".")
        if not s:
            raise ValueError(f"Leerer Wert für {key_name}." if is_de else f"Empty value for {key_name}.")
        fval = float(s)
        if not np.isfinite(fval):
            raise ValueError(f"Nicht endlicher Wert für {key_name}." if is_de else f"Non-finite value for {key_name}.")
        return fval

    def _validate_sexp_parameters(self, forms: List[Any]) -> Optional[str]:
        is_de = self.lang == "de"
        has_session_name = False
        track_count = 0
        numeric_keys = (
            ":bf",
            ":vol",
            ":volc",
            ":vol_ramp",
            ":t_on",
            ":t_off",
            ":t_att",
            ":bfm_mf",
            ":bfm_md",
            ":pam_mf",
            ":pam_md",
        )

        for form in forms:
            if not isinstance(form, list) or not form:
                continue
            plist = _plist_to_dict(form)
            if ":session_name" in plist:
                sname = str(plist[":session_name"]).strip()
                if not sname:
                    return ":Session_name darf nicht leer sein." if is_de else ":Session_name cannot be empty."
                has_session_name = True
            elif ":track_name" in plist or ":channels" in plist or ":track_time" in plist:
                track_count += 1
                tname = str(plist.get(":track_name", "")).strip()
                if not tname:
                    return (
                        f"Track {track_count}: :Track_name fehlt oder ist leer."
                        if is_de
                        else f"Track {track_count}: :Track_name is missing or empty."
                    )
                if ":track_time" not in plist:
                    return (
                        f"Track '{tname}': :Track_time fehlt."
                        if is_de
                        else f"Track '{tname}': :Track_time is missing."
                    )
                try:
                    dur = self._parse_strict_number(plist[":track_time"], ":track_time", is_de)
                except ValueError as exc:
                    return f"Track '{tname}': {exc}"
                if dur <= 0.0:
                    return (
                        f"Track '{tname}': :Track_time muss größer als 0 sein."
                        if is_de
                        else f"Track '{tname}': :Track_time must be greater than 0."
                    )

                ch_list = plist.get(":channels")
                if not isinstance(ch_list, list) or not ch_list:
                    return (
                        f"Track '{tname}': :CHANNELS fehlt oder ist leer."
                        if is_de
                        else f"Track '{tname}': :CHANNELS is missing or empty."
                    )
                channel_forms = (
                    ch_list[0]
                    if (
                        len(ch_list) == 1
                        and isinstance(ch_list[0], list)
                        and ch_list[0]
                        and isinstance(ch_list[0][0], list)
                    )
                    else ch_list
                )
                for s_pos, ch_form in enumerate(channel_forms):
                    if not isinstance(ch_form, list):
                        return (
                            f"Track '{tname}', Kanal {s_pos}: Ungültiger Kanalblock."
                            if is_de
                            else f"Track '{tname}', channel {s_pos}: Invalid channel form."
                        )
                    ch_plist = _plist_to_dict(ch_form)
                    for nkey in numeric_keys:
                        if nkey in ch_plist:
                            try:
                                self._parse_strict_number(ch_plist[nkey], nkey, is_de)
                            except ValueError as exc:
                                return f"Track '{tname}', Kanal {s_pos}: {exc}"

        if not has_session_name:
            return (
                "Hinweis: :Session_name nicht gefunden (Fallback-Name wird verwendet)."
                if is_de
                else "Notice: :Session_name not found (fallback name will be used)."
            )
        if track_count == 0:
            return (
                "Mindestens ein Track (:Track_name / :CHANNELS) ist erforderlich."
                if is_de
                else "At least one track (:Track_name / :CHANNELS) is required."
            )
        return None

    def _validate_raw_ui(self) -> bool:
        is_de = self.lang == "de"
        raw_txt = self.raw_textbox.get("1.0", "end").strip()
        if not raw_txt:
            self.lbl_err.configure(
                text="S-Expression-Text ist leer." if is_de else "S-expression text is empty.",
                text_color="#e5484d",
            )
            return False

        bracket_err = self._validate_sexp_brackets(raw_txt, is_de)
        if bracket_err:
            self.lbl_err.configure(text=bracket_err, text_color="#e5484d")
            return False

        forms = _parse_sexp_forms(_tokenize_sexp(raw_txt))
        if not forms:
            self.lbl_err.configure(
                text="Keine gültigen S-Expression-Blöcke gefunden." if is_de else "No valid S-expression forms found.",
                text_color="#e5484d",
            )
            return False

        param_err = self._validate_sexp_parameters(forms)
        if param_err:
            is_notice = param_err.startswith("Hinweis:") or param_err.startswith("Notice:")
            self.lbl_err.configure(text=param_err, text_color="#f5b041" if is_notice else "#e5484d")
            return is_notice

        self.lbl_err.configure(
            text="Klammern und Parameter sind gültig." if is_de else "Parentheses and parameters are valid.",
            text_color="#2ecc71",
        )
        return True

    def _parse_raw_text_to_session(self) -> Optional[SessionConfig]:
        is_de = self.lang == "de"
        raw_txt = self.raw_textbox.get("1.0", "end").strip()
        if not raw_txt:
            self.lbl_err.configure(text=self._t("creator_err_name"), text_color="#e5484d")
            return None

        bracket_err = self._validate_sexp_brackets(raw_txt, is_de)
        if bracket_err:
            self.lbl_err.configure(text=bracket_err, text_color="#e5484d")
            return None

        try:
            forms = _parse_sexp_forms(_tokenize_sexp(raw_txt))
            if not forms:
                self.lbl_err.configure(
                    text="Ungültiger S-Expression-Code." if is_de else "Invalid S-expression.",
                    text_color="#e5484d",
                )
                return None

            param_err = self._validate_sexp_parameters(forms)
            if param_err and not (param_err.startswith("Hinweis:") or param_err.startswith("Notice:")):
                self.lbl_err.configure(text=param_err, text_color="#e5484d")
                return None

            s_name = self.entry_session_name.get().strip() or "Custom Session"
            creator = self.entry_creator.get().strip() or "SmartStim"
            tracks: List[TrackConfig] = []

            for form in forms:
                if not isinstance(form, list) or not form:
                    continue
                plist = _plist_to_dict(form)
                if ":session_name" in plist:
                    s_name = str(plist[":session_name"])
                    if ":creator" in plist:
                        creator = str(plist[":creator"])
                elif ":track_name" in plist or ":channels" in plist or ":track_time" in plist:
                    t_name = str(plist.get(":track_name", f"Track-{len(tracks) + 1}"))
                    t_time = max(0.05, _to_float(plist.get(":track_time", 60.0), 60.0))
                    t_num = _to_int(plist.get(":track_number", len(tracks) + 1), len(tracks) + 1)
                    subs: List[SubtrackConfig] = []
                    ch_list = plist.get(":channels")
                    if isinstance(ch_list, list):
                        channel_forms = (
                            ch_list[0]
                            if (
                                len(ch_list) == 1
                                and isinstance(ch_list[0], list)
                                and ch_list[0]
                                and isinstance(ch_list[0][0], list)
                            )
                            else ch_list
                        )
                        for s_pos, ch_form in enumerate(channel_forms):
                            if not isinstance(ch_form, list):
                                continue
                            ch_plist = _plist_to_dict(ch_form)
                            bf_raw = ch_plist.get(":bf")
                            ton_raw = ch_plist.get(":t_on")
                            toff_raw = ch_plist.get(":t_off")
                            wave_raw = ch_plist.get(":wave", ch_plist.get(":waveform", "sine"))
                            wave_val = _normalize_wave_type(wave_raw, "sine")
                            lfo_wave_raw = ch_plist.get(":lfo_wave", ch_plist.get(":lfo_waveform", wave_val))
                            lfo_wave_val = _normalize_wave_type(lfo_wave_raw, wave_val)
                            subs.append(
                                SubtrackConfig(
                                    index=_to_int(ch_plist.get(":channel", s_pos), s_pos),
                                    bf=_to_float(bf_raw, 280.0) if bf_raw is not None else None,
                                    vol=_to_float(ch_plist.get(":vol", 80.0), 80.0),
                                    vol_c=_to_float(ch_plist.get(":volc", 0.0), 0.0),
                                    vol_ramp_sec=max(0.0, _to_float(ch_plist.get(":vol_ramp", 0.0), 0.0)),
                                    t_on=_to_float(ton_raw, 0.0) if ton_raw is not None else None,
                                    t_off=_to_float(toff_raw, 0.0) if toff_raw is not None else None,
                                    t_att=_to_float(ch_plist.get(":t_att", 0.0), 0.0),
                            vol_cap_pct=_coerce_loaded_vol_cap_pct(ch_plist.get(":vol_cap_pct", ch_plist.get(":vol-cap-pct", 100.0))),
                                    sine_mix=max(0.0, min(0.9, _to_float(ch_plist.get(":sine_mix", ch_plist.get(":sine-mix", 0.0)), 0.0))),
                                    wave_type=wave_val,
                                    lfo_wave_type=lfo_wave_val,
                                    bfm_act=parse_bool(ch_plist.get(":bfm_act", False), False),
                                    bfm_mf=_to_float(ch_plist.get(":bfm_mf", 0.0), 0.0),
                                    bfm_md=_to_float(ch_plist.get(":bfm_md", 0.0), 0.0),
                                    pam_act=parse_bool(ch_plist.get(":pam_act", False), False),
                                    pam_mf=_to_float(ch_plist.get(":pam_mf", 0.0), 0.0),
                                    pam_md=_to_float(ch_plist.get(":pam_md", 0.0), 0.0),
                                )
                            )
                    while len(subs) < 2:
                        subs.append(
                            SubtrackConfig(
                                index=len(subs),
                                bf=280.0,
                                vol=0.8,
                                wave_type="sine",
                                lfo_wave_type="sine",
                            )
                        )
                    tracks.append(TrackConfig(index=t_num, name=t_name, duration=t_time, subtracks=subs))

            if not tracks:
                tracks = [self._default_track(1)]

            self.lbl_err.configure(text="")
            now_str = datetime.datetime.now().strftime("%d/%m/%Y %I:%M:%S %p")
            return SessionConfig(
                name=s_name,
                channels=max(2, max(len(t.subtracks) for t in tracks)),
                tracks=tracks,
                is_playlist=False,
                creator=creator,
                creation=now_str,
                modification=now_str,
                meter_scale=ALASS2_METER_SCALE,
            )
        except Exception as exc:
            self.lbl_err.configure(text=str(exc), text_color="#e5484d")
            return None

    def _sync_raw_to_form(self):
        sess = self._parse_raw_text_to_session()
        if sess is None:
            return
        self.entry_session_name.delete(0, "end")
        self.entry_session_name.insert(0, sess.name)
        self.entry_creator.delete(0, "end")
        self.entry_creator.insert(0, sess.creator)
        self._tracks = sess.tracks
        if hasattr(self, "_strip_default_gate_from_tracks"):
            self._strip_default_gate_from_tracks(self._tracks)
        self._selected_idx = 0
        self._rebuild_track_list()
        self._load_track_to_form(0)

    def _on_tab_changed(self):
        current_tab = self.tabs.get()
        if current_tab == self._last_tab:
            return
        if current_tab == self.tab_raw_label:
            self._sync_form_to_raw()
        elif current_tab == self.tab_form_label and self._last_tab == self.tab_raw_label:
            self._sync_raw_to_form()
        self._last_tab = current_tab

    def _collect_session(self) -> Optional[SessionConfig]:
        if self.tabs.get() == self.tab_raw_label:
            return self._parse_raw_text_to_session()
        return self._collect_form_session()

    def _apply_to_player(self):
        sess = self._collect_session()
        if sess is None:
            return
        self._save_dialog_size()
        self.player_app.load_session_direct(sess)
        self.destroy()

    def _save_and_load(self):
        sess = self._collect_session()
        if sess is None:
            return
        start_dir = self.player_app.last_dir if os.path.isdir(self.player_app.last_dir) else os.path.expanduser("~")
        default_file = f"{sanitize_filename(sess.name)}.essound"
        target = filedialog.asksaveasfilename(
            parent=self,
            title=self._t("dialog_save_alass2_title"),
            initialdir=start_dir,
            initialfile=default_file,
            defaultextension=".essound",
            filetypes=[(self._t("filter_essound"), "*.essound"),
                (self._t("filter_alass2"), "*.alass2"), (self._t("filter_all_files"), "*.*")],
        )
        if not target:
            return
        saved_fp = save_sexp_session(target, sess)
        self.player_app.last_dir = os.path.dirname(saved_fp)
        self._save_dialog_size()
        self.destroy()


class AboutDialog(ctk.CTkToplevel):
    """Info dialog showing application name, version, and creator."""

    def __init__(self, master: "EStimPlayerApp", language: str = "en"):
        super().__init__(master=master)
        self.lang = language if language in VALID_LANGUAGES else "en"
        self.title(tr_text(self.lang, "about_title"))
        self.geometry("420x200")
        self.minsize(400, 200)
        self.resizable(True, True)
        self.transient(master)
        self.grab_set()

        self.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            master=self,
            text=tr_text(self.lang, "about_heading"),
            font=ctk.CTkFont(size=18, weight="bold"),
        ).grid(row=0, column=0, padx=20, pady=(13, 2))

        ctk.CTkLabel(
            master=self,
            text=tr_text(self.lang, "about_version", version=APP_VERSION),
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color="#3b8ed0",
        ).grid(row=1, column=0, padx=20, pady=(2, 2))

        ctk.CTkLabel(
            master=self,
            text=tr_text(self.lang, "about_creator", creator=APP_CREATOR),
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color="gray80",
        ).grid(row=2, column=0, padx=20, pady=(2, 3))

        ctk.CTkLabel(
            master=self,
            text=tr_text(self.lang, "about_desc"),
            wraplength=340,
            justify="center",
            font=ctk.CTkFont(size=12),
        ).grid(row=3, column=0, padx=20, pady=(2, 9))

        ctk.CTkButton(
            master=self,
            text=tr_text(self.lang, "about_btn_close"),
            width=110,
            command=self.destroy,
        ).grid(row=4, column=0, padx=20, pady=(2, 11))


class SettingsDialog(ctk.CTkToplevel):
    """Settings dialog for window size, master volume, export volume, directory, language, and track start."""

    def __init__(
        self,
        master: "EStimPlayerApp",
        current_width: int,
        current_height: int,
        last_dir: str,
        master_vol: float,
        language: str = "en",
        export_vol_pct: Optional[int] = None,
        start_on_double_click: bool = True,
        icon_path: str = "",
    ):
        super().__init__(master=master)
        self.player_app = master
        self.lang = language if language in VALID_LANGUAGES else "en"
        self.title(tr_text(self.lang, "settings_title"))
        sw = max(560, _to_int(getattr(master, "settings_width", 680), 680))
        sh = max(440, _to_int(getattr(master, "settings_height", 465), 465))
        dlg_w = max(560, _to_int(getattr(master, "settings_width", 680), 680))
        dlg_h = max(440, _to_int(getattr(master, "settings_height", 465), 465))
        self.geometry(f"{dlg_w}x{dlg_h}")
        self.minsize(560, 440)
        self.wm_maxsize(4096, 4096)
        self.resizable(True, True)
        self._last_dialog_w = sw
        self._last_dialog_h = sh
        self.bind("<Configure>", self._on_settings_configure, add="+")
        self.protocol("WM_DELETE_WINDOW", self._on_settings_close)
        self.transient(master)
        self.grab_set()
        self._dialog_ready = False
        self._settings_init_done = False
        self._ready_after_id = None
        self._init_after_id = None
        def _arm_dialog_ready():
            if self.winfo_exists():
                self._settings_init_done = True
                self._dialog_ready = True
        self._init_after_id = self.after(150, lambda: setattr(self, "_settings_init_done", True) if self.winfo_exists() else None)
        self._ready_after_id = self.after(450, _arm_dialog_ready)

        self.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(master=self, text=tr_text(self.lang, "settings_width")).grid(
            row=0, column=0, padx=(16, 8), pady=(18, 6), sticky="w"
        )
        self.entry_width = ctk.CTkEntry(master=self)
        self.entry_width.insert(0, str(current_width))
        self.entry_width.grid(row=0, column=1, padx=(8, 16), pady=(18, 6), sticky="ew")

        ctk.CTkLabel(master=self, text=tr_text(self.lang, "settings_height")).grid(
            row=1, column=0, padx=(16, 8), pady=6, sticky="w"
        )
        self.entry_height = ctk.CTkEntry(master=self)
        self.entry_height.insert(0, str(current_height))
        self.entry_height.grid(row=1, column=1, padx=(8, 16), pady=6, sticky="ew")

        ctk.CTkLabel(master=self, text=tr_text(self.lang, "settings_last_dir")).grid(
            row=2, column=0, padx=(16, 8), pady=6, sticky="w"
        )
        self.entry_last_dir = ctk.CTkEntry(master=self)
        self.entry_last_dir.insert(0, last_dir)
        self.entry_last_dir.grid(row=2, column=1, padx=(8, 16), pady=6, sticky="ew")

        ctk.CTkLabel(master=self, text=tr_text(self.lang, "settings_icon_path")).grid(
            row=3, column=0, padx=(16, 8), pady=6, sticky="w"
        )
        icon_row = ctk.CTkFrame(master=self, fg_color="transparent")
        icon_row.grid(row=3, column=1, padx=(8, 16), pady=6, sticky="ew")
        icon_row.grid_columnconfigure(0, weight=1)
        self.entry_icon_path = ctk.CTkEntry(
            master=icon_row,
            placeholder_text="e-stim-player.png oder /pfad/zum/icon.png",
        )
        self.entry_icon_path.grid(row=0, column=0, sticky="ew")
        if icon_path:
            self.entry_icon_path.insert(0, icon_path)
        ctk.CTkButton(
            master=icon_row,
            text=tr_text(self.lang, "settings_browse"),
            width=96,
            command=self._browse_icon_path,
        ).grid(row=0, column=1, padx=(6, 0))
        ctk.CTkButton(
            master=icon_row,
            text=tr_text(self.lang, "settings_reset_icon"),
            width=76,
            fg_color="transparent",
            border_width=1,
            command=self._reset_icon_path,
        ).grid(row=0, column=2, padx=(6, 0))

        ctk.CTkLabel(master=self, text=tr_text(self.lang, "settings_master_vol")).grid(
            row=4, column=0, padx=(16, 8), pady=6, sticky="w"
        )
        self.entry_vol = ctk.CTkEntry(master=self)
        self.entry_vol.insert(0, str(int(round(master_vol * 100))))
        self.entry_vol.grid(row=4, column=1, padx=(8, 16), pady=6, sticky="ew")

        ctk.CTkLabel(master=self, text=tr_text(self.lang, "settings_export_vol")).grid(
            row=5, column=0, padx=(16, 8), pady=6, sticky="w"
        )
        self.entry_export_vol = ctk.CTkEntry(master=self)
        if export_vol_pct is not None and not isinstance(export_vol_pct, bool):
            self.entry_export_vol.insert(0, str(max(0, min(200, _to_int(export_vol_pct, 70)))))
        self.entry_export_vol.grid(row=5, column=1, padx=(8, 16), pady=6, sticky="ew")

        ctk.CTkLabel(master=self, text=tr_text(self.lang, "settings_language")).grid(
            row=6, column=0, padx=(16, 8), pady=6, sticky="w"
        )
        self.option_lang = ctk.CTkOptionMenu(
            master=self,
            values=[LANGUAGE_LABELS[code] for code in VALID_LANGUAGES],
        )
        self.option_lang.set(LANGUAGE_LABELS.get(self.lang, "English"))
        self.option_lang.grid(row=6, column=1, padx=(8, 16), pady=6, sticky="ew")

        ctk.CTkLabel(master=self, text=tr_text(self.lang, "settings_track_start")).grid(
            row=7, column=0, padx=(16, 8), pady=6, sticky="w"
        )
        self._label_double = tr_text(self.lang, "settings_track_start_double")
        self._label_single = tr_text(self.lang, "settings_track_start_single")
        self.option_track_start = ctk.CTkOptionMenu(
            master=self,
            values=[self._label_double, self._label_single],
        )
        self.option_track_start.set(self._label_double if bool(start_on_double_click) else self._label_single)
        self.option_track_start.grid(row=7, column=1, padx=(8, 16), pady=6, sticky="ew")

        ctk.CTkLabel(master=self, text=tr_text(self.lang, "settings_gate_allass2_smrtstim4")).grid(
            row=8, column=0, padx=(16, 8), pady=6, sticky="w"
        )
        self.switch_gate_allass2_smrtstim4 = ctk.CTkSwitch(master=self, text="")
        self.switch_gate_allass2_smrtstim4.grid(row=8, column=1, padx=(8, 16), pady=6, sticky="w")
        if bool(getattr(self.player_app, "gate_allass2_smrtstim4", False)):
            self.switch_gate_allass2_smrtstim4.select()
        else:
            self.switch_gate_allass2_smrtstim4.deselect()
        fade_init_ms = set_flac_loop_fade_sec(FLAC_LOOP_FADE_SEC) * 1000.0
        ctk.CTkLabel(master=self, text=tr_text(self.lang, "settings_flac_loop_fade")).grid(
            row=9, column=0, padx=(16, 8), pady=6, sticky="w"
        )
        fade_row = ctk.CTkFrame(master=self, fg_color="transparent")
        fade_row.grid(row=9, column=1, padx=(8, 16), pady=6, sticky="ew")
        self.lbl_flac_loop_fade_val = ctk.CTkLabel(
            master=fade_row, text=f"{fade_init_ms:.0f} ms", width=68, anchor="e"
        )
        self.lbl_flac_loop_fade_val.pack(side="right", padx=(8, 0))
        def _on_flac_loop_fade_slide(v):
            ms = round(max(0.0, min(1000.0, float(v))) / 10.0) * 10.0
            sec = set_flac_loop_fade_sec(ms / 1000.0)
            self.lbl_flac_loop_fade_val.configure(text=f"{sec * 1000.0:.0f} ms")
        self.slider_flac_loop_fade = ctk.CTkSlider(
            master=fade_row, from_=0.0, to=1000.0, number_of_steps=100,
            command=_on_flac_loop_fade_slide
        )
        self.slider_flac_loop_fade.set(fade_init_ms)
        self.slider_flac_loop_fade.pack(side="left", fill="x", expand=True)

        self.lbl_info = ctk.CTkLabel(
            master=self,
            text=tr_text(self.lang, "settings_file_info", path=get_settings_path()),
            font=ctk.CTkFont(size=11),
            text_color="gray70",
        )
        self.lbl_info.grid(row=10, column=0, columnspan=2, padx=16, pady=(6, 4), sticky="w")

        btn_frame = ctk.CTkFrame(master=self, fg_color="transparent")
        btn_frame.grid(row=11, column=0, columnspan=2, padx=16, pady=(10, 14), sticky="ew")
        btn_frame.grid_columnconfigure((0, 1), weight=1)

        ctk.CTkButton(
            master=btn_frame,
            text=tr_text(self.lang, "settings_btn_current_size"),
            command=self._fill_current_size,
        ).grid(row=0, column=0, padx=(0, 6), sticky="ew")
        ctk.CTkButton(
            master=btn_frame,
            text=tr_text(self.lang, "settings_btn_save"),
            command=self._save_and_apply,
        ).grid(row=0, column=1, padx=(6, 0), sticky="ew")

    def _fill_current_size(self):
        self.entry_width.delete(0, "end")
        self.entry_width.insert(0, str(self.player_app.winfo_width()))
        self.entry_height.delete(0, "end")
        self.entry_height.insert(0, str(self.player_app.winfo_height()))

    def _save_and_apply(self):
        try:
            w = int(self.entry_width.get().strip())
            h = int(self.entry_height.get().strip())
            vol_pct = int(self.entry_vol.get().strip())
            if w < 400 or h < 300:
                self.lbl_info.configure(text=tr_text(self.lang, "settings_err_min_size"), text_color="#e5484d")
                return
            if not (0 <= vol_pct <= 100):
                self.lbl_info.configure(text=tr_text(self.lang, "settings_err_vol_range"), text_color="#e5484d")
                return

            raw_exp = self.entry_export_vol.get().strip()
            if raw_exp == "":
                parsed_exp_vol: Optional[int] = None
            else:
                exp_val = int(raw_exp)
                if not (0 <= exp_val <= 200):
                    self.lbl_info.configure(
                        text=tr_text(self.lang, "settings_err_export_vol_range"), text_color="#e5484d"
                    )
                    return
                parsed_exp_vol = exp_val
        except ValueError:
            self.lbl_info.configure(text=tr_text(self.lang, "settings_err_invalid_int"), text_color="#e5484d")
            return

        selected_label = self.option_lang.get().strip()
        selected_lang = LABEL_TO_LANGUAGE.get(selected_label, self.lang)
        start_double_click = self.option_track_start.get().strip() == self._label_double
        last_dir = self.entry_last_dir.get().strip() or self.player_app.last_dir
        gate_flag = bool(self.switch_gate_allass2_smrtstim4.get()) if hasattr(self, "switch_gate_allass2_smrtstim4") else False
        icon_path = self.entry_icon_path.get().strip()
        if hasattr(self, "slider_flac_loop_fade"):
            set_flac_loop_fade_sec(float(self.slider_flac_loop_fade.get()) / 1000.0)
        self.player_app.apply_and_save_settings(
            w,
            h,
            last_dir,
            vol_pct / 100.0,
            language=selected_lang,
            export_vol_pct=parsed_exp_vol,
            start_on_double_click=start_double_click,
            gate_allass2_smrtstim4=gate_flag,
            icon_path=icon_path,
        )
        self._save_settings_dialog_size()
        self.destroy()

    def _browse_icon_path(self):
        current = self.entry_icon_path.get().strip()
        start_dir = (
            os.path.dirname(current)
            if os.path.isfile(current)
            else (self.player_app.last_dir if os.path.isdir(self.player_app.last_dir) else os.path.expanduser("~"))
        )
        selected = filedialog.askopenfilename(
            parent=self,
            initialdir=start_dir,
            title=tr_text(self.lang, "settings_icon_path"),
            filetypes=[("PNG-Dateien", "*.png"), ("Alle Dateien", "*.*")],
        )
        if selected:
            self.entry_icon_path.delete(0, "end")
            self.entry_icon_path.insert(0, selected)

    def _reset_icon_path(self):
        self.entry_icon_path.delete(0, "end")
        self.player_app.icon_path = ""
        self.player_app.load_app_icon()


    def _on_settings_configure(self, event=None):
        if event is not None and event.widget is not self:
            return
        w = int(getattr(event, "width", 0) or 0)
        h = int(getattr(event, "height", 0) or 0)
        if w >= 560 and h >= 440:
            self._last_dialog_w = w
            self._last_dialog_h = h

    def _on_settings_close(self):
        self._save_settings_dialog_size()
        self.destroy()

    def _save_settings_dialog_size(self):
        if not getattr(self, '_dialog_ready', False):
            return
        if not getattr(self, '_settings_init_done', False):
            return
        app = getattr(self, "player_app", None) or getattr(self, "master", None)
        if app is None:
            return
        try:
            self.update_idletasks()
            w = int(self.winfo_width())
            h = int(self.winfo_height())
        except Exception:
            w, h = 0, 0
        if w < 560:
            w = getattr(self, "_last_dialog_w", getattr(app, "settings_width", 680))
        if h < 440:
            h = getattr(self, "_last_dialog_h", getattr(app, "settings_height", 465))
        app.settings_width = max(560, int(w))
        app.settings_height = max(440, int(h))
        if hasattr(app, "_persist_current_settings"):
            app._persist_current_settings()

import os as _os





# --- CTK6_PBAR_R0_PERM_START ---
def _ctk6_apply_progressbar_r0(root_widget):
    try:
        stack = [root_widget]
        while stack:
            w = stack.pop()
            try:
                stack.extend(w.winfo_children())
            except Exception:
                pass
            if w.__class__.__name__ == "CTkProgressBar":
                try:
                    w.configure(corner_radius=0)
                    if hasattr(w, "_draw"):
                        w._draw(no_color_updates=False)
                except Exception:
                    pass
    except Exception:
        pass
# --- CTK6_PBAR_R0_PERM_END ---


# --- CTK6_SEGBTN_PERM_START ---
def _ctk6_sync_segmented_buttons(root_widget):
    try:
        stack = [root_widget]
        while stack:
            w = stack.pop()
            try:
                stack.extend(w.winfo_children())
            except Exception:
                pass
            if w.__class__.__name__ == "CTkSegmentedButton":
                try:
                    canvas = getattr(w, "_canvas", None)
                    parent = w.master
                    bg_hex = None
                    for attr in ("_fg_color", "_bg_color"):
                        val = getattr(parent, attr, None)
                        if isinstance(val, (list, tuple)) and len(val) >= 2:
                            val = val[1]
                        if isinstance(val, str) and val.startswith("#"):
                            bg_hex = val
                            break
                    if not bg_hex:
                        bg_hex = "#2b2b2b"
                    w.configure(fg_color=bg_hex)
                    if canvas is not None:
                        canvas.configure(bg=bg_hex)
                    if hasattr(w, "_draw"):
                        w._draw(no_color_updates=True)
                except Exception:
                    pass
    except Exception:
        pass
# --- CTK6_SEGBTN_PERM_END ---

# --- CTK6_SEGBTN_DRAW_WRAP_START ---
try:
    import customtkinter as _ctk_draw_mod
    _ctk6_orig_seg_draw = _ctk_draw_mod.CTkSegmentedButton._draw

    def _ctk6_hide_seg_inner(widget):
        canvas = getattr(widget, "_canvas", None)
        if canvas is not None:
            try:
                canvas.configure(highlightthickness=0)
                canvas.itemconfigure("inner_parts", state="hidden")
            except Exception:
                pass

    def _ctk6_seg_draw_wrapped(self, *args, **kwargs):
        res = _ctk6_orig_seg_draw(self, *args, **kwargs)
        _ctk6_hide_seg_inner(self)
        try:
            self.after_idle(lambda w=self: _ctk6_hide_seg_inner(w))
        except Exception:
            pass
        return res

    if not getattr(_ctk_draw_mod.CTkSegmentedButton._draw, "_ctk6_wrapped", False):
        _ctk6_seg_draw_wrapped._ctk6_wrapped = True
        _ctk_draw_mod.CTkSegmentedButton._draw = _ctk6_seg_draw_wrapped
except Exception:
    pass
# --- CTK6_SEGBTN_DRAW_WRAP_END ---

# --- T_ATT_ENV_START ---
def _build_t_att_envelope(t_arr, t_att_sec, t_on_sec=0.0):
    """Kurzzeitige Attack-Hüllkurve (0..1) beim Gate-/Subtrack-Einsatz."""
    import numpy as np
    att = max(0.0, float(t_att_sec or 0.0))
    arr = np.asarray(t_arr, dtype=np.float32)
    if att <= 1e-6 or arr.size == 0:
        return np.ones_like(arr, dtype=np.float32)
    rel = arr - max(0.0, float(t_on_sec or 0.0))
    env = np.clip(rel / att, 0.0, 1.0)
    smooth = 0.5 - 0.5 * np.cos(np.pi * env)
    smooth = np.where(rel <= 0.0, 0.0, smooth)
    smooth = np.where(rel >= att, 1.0, smooth)
    return smooth.astype(np.float32, copy=False)
# --- T_ATT_ENV_END ---

def _ctk6_sync_dark_panels(root_widget):
    """Gleiche helle Canvas-/Segment-Flächen unter CTk 6.0.0 + circle_shapes an."""
    try:
        import customtkinter as ctk
        if ctk.get_appearance_mode() != "Dark":
            return
        dark_bg = "#2b2b2b"
        dark_panel = "#1f1f1f"
        stack = [root_widget]
        while stack:
            w = stack.pop()
            try:
                stack.extend(w.winfo_children())
            except Exception:
                pass
            cls_name = w.__class__.__name__
            canvas = getattr(w, "_canvas", None) or getattr(w, "_parent_canvas", None)
            if cls_name == "CTkTabview":
                seg = getattr(w, "_segmented_button", None)
                if seg is not None:
                    for fn in (
                        lambda: seg.configure(fg_color=dark_panel, bg_color="transparent"),
                        lambda: getattr(seg, "_canvas", None).configure(bg=dark_panel, highlightthickness=0),
                    ):
                        try:
                            fn()
                        except Exception:
                            pass
                    btns = getattr(seg, "_buttons_dict", None) or {}
                    for b in btns.values():
                        try:
                            b.configure(bg_color=dark_panel)
                        except Exception:
                            pass
            elif cls_name == "CTkSegmentedButton":
                try:
                    w.configure(bg_color="transparent")
                except Exception:
                    pass
                if canvas is not None:
                    try:
                        canvas.configure(bg=dark_panel, highlightthickness=0)
                    except Exception:
                        pass
                btns = getattr(w, "_buttons_dict", None) or {}
                for b in btns.values():
                    try:
                        b.configure(bg_color=dark_panel)
                    except Exception:
                        pass
            elif cls_name == "CTkScrollableFrame":
                parent_canvas = getattr(w, "_parent_canvas", None)
                if parent_canvas is not None:
                    try:
                        parent_canvas.configure(bg=dark_bg, highlightthickness=0)
                    except Exception:
                        pass
            elif cls_name == "CTkButton" and canvas is not None:
                try:
                    canvas.configure(highlightthickness=0)
                    parent_bg = dark_bg
                    try:
                        p = w.master
                        p_fg = p.cget("fg_color") if p is not None else None
                        if isinstance(p_fg, (list, tuple)) and len(p_fg) > 1 and p_fg[1] != "transparent":
                            parent_bg = p_fg[1]
                        elif isinstance(p_fg, str) and p_fg not in ("", "transparent"):
                            parent_bg = p_fg
                    except Exception:
                        pass
                    if isinstance(parent_bg, str) and parent_bg.startswith("#"):
                        canvas.configure(bg=parent_bg)
                    try:
                        w.configure(bg_color=parent_bg)
                        if cls_name in ("CTkButton", "CTkProgressBar"):
                            try:
                                w.configure(border_color="#2b303a")
                            except Exception:
                                pass
                    except Exception:
                        pass
                    lbl = getattr(w, "_text_label", None)
                    if lbl is not None:
                        fg = w.cget("fg_color")
                        fg_col = fg[1] if isinstance(fg, (list, tuple)) and len(fg) > 1 else fg
                        if fg_col in (None, "", "transparent"):
                            fg_col = parent_bg
                        lbl.configure(bg=fg_col, bd=0, highlightthickness=0)
                except Exception:
                    pass
    except Exception as exc:
        print(f"[BRIGHT-AUDIT-ERR] {exc!r}")


class EStimPlayerApp(ctk.CTk):
    def __init__(self, initial_file: Optional[str] = None, sample_rate: int = DEFAULT_SAMPLE_RATE):
        super().__init__(className="E-StimPlayer")
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        loaded = load_settings(900, 620, 0.7, "off", None, 0, default_pan=0.0, default_language="en")
        if isinstance(loaded, dict) and loaded.get("flac_loop_fade_sec") is not None:
            set_flac_loop_fade_sec(loaded.get("flac_loop_fade_sec"))
        self.flac_loop_fade_sec = set_flac_loop_fade_sec(FLAC_LOOP_FADE_SEC)
        win_w = loaded["window_width"]
        win_h = loaded["window_height"]
        self.creator_width = max(740, _to_int(loaded.get("creator_width", 860), 860))
        self.creator_height = max(520, _to_int(loaded.get("creator_height", 620), 620))
        self.settings_width = max(560, _to_int(loaded.get("settings_width", 680), 680))
        self.settings_height = max(440, _to_int(loaded.get("settings_height", 465), 465))
        self.last_dir = loaded["last_dir"]
        self.master_vol = _to_float(loaded["master_vol"], 0.7)
        self.pan = max(-1.0, min(1.0, _to_float(loaded.get("pan", 0.0), 0.0)))
        self.language = loaded.get("language", "en") if loaded.get("language") in VALID_LANGUAGES else "en"
        self.last_session: Optional[str] = loaded["last_session"]
        self.last_track_idx: int = 0
        self.export_vol_pct: Optional[int] = loaded.get("export_vol_pct")
        self.start_on_double_click: bool = parse_bool(loaded.get("start_on_double_click"), True)
        self.gate_allass2_smrtstim4: bool = parse_bool(loaded.get("gate_allass2_smrtstim4"), False)
        self.icon_path: str = str(loaded.get("icon_path") or "").strip()
        globals()["_ACTIVE_GATE_ALLASS2_SMRTSTIM4"] = bool(self.gate_allass2_smrtstim4)

        self.title(self._t("app_title"))
        self.geometry(f"{win_w}x{win_h}")
        self.protocol("WM_DELETE_WINDOW", self.on_close)

        self.session: Optional[SessionConfig] = None
        self.sample_rate = max(8000, _to_int(sample_rate, DEFAULT_SAMPLE_RATE))
        self.synth = SmartStimSynthesizer(sample_rate=self.sample_rate, meter_scale=DEFAULT_AUDIO_METER_SCALE)

        self.is_playing = False
        self.is_exporting = False
        self._seek_requested = False
        self._gapless_transition = False
        self._syncing_seek_slider = False
        self._last_settings_save = 0.0
        self.loop_mode = _normalize_loop_key(loaded["loop_mode"], "off")
        self.current_track_idx = 0
        self._reset_detail_vol_cache()
        self.track_elapsed = 0.0
        self._latest_meter_levels = (0.0, 0.0)
        self._latest_lr_vol_pct = (0.0, 0.0)
        self._lock = threading.Lock()
        self._stop_event = threading.Event()
        self._play_thread: Optional[threading.Thread] = None

        self._build_menu()
        self._build_ui()
        self.load_app_icon()
        self.after(50, self._meter_tick)

        startup_file = initial_file if (initial_file and os.path.isfile(initial_file)) else self.last_session
        if startup_file:
            self.load_file(startup_file, preferred_track_idx=0)

    def load_app_icon(self):
        script_dir = os.path.dirname(os.path.abspath(__file__))
        configured_path = str(getattr(self, "icon_path", "") or "").strip()
        candidates: list[str] = []
        if configured_path:
            expanded = os.path.expanduser(configured_path)
            if os.path.isabs(expanded):
                candidates.append(expanded)
            else:
                candidates.append(os.path.join(script_dir, expanded))
        candidates.extend([
            os.path.join(script_dir, "e-stim-player.png"),
            "/usr/share/pixmaps/e-stim-player.png",
        ])
        icon_path = next((p for p in candidates if os.path.isfile(p)), None)

        if icon_path:
            try:
                self.icon_image = tk.PhotoImage(file=icon_path)
                self.iconphoto(True, self.icon_image)
                print(f"Icon erfolgreich geladen: {icon_path}")
            except Exception as e:
                print(f"Fehler beim Laden des Icons (wird ignoriert): {e}")
        else:
            print("Kein Icon gefunden, Programm startet normal.")

    def _t(self, key: str, **kwargs) -> str:
        return tr_text(self.language, key, **kwargs)

    def _loop_display_values(self) -> List[str]:
        return [self._t("loop_off"), self._t("loop_track"), self._t("loop_session")]

    def _loop_key_to_display(self, key: str) -> str:
        norm = _normalize_loop_key(key, "off")
        return self._t(f"loop_{norm}")

    def _loop_display_to_key(self, label: str) -> str:
        mapping = {
            self._t("loop_off"): "off",
            self._t("loop_track"): "track",
            self._t("loop_session"): "session",
        }
        return mapping.get(label, _normalize_loop_key(label, "off"))

    @staticmethod
    def _session_total_duration(session: Optional[SessionConfig]) -> float:
        if not session or not session.tracks:
            return 0.0
        return float(sum(max(0.05, _to_float(t.duration, 0.05)) for t in session.tracks))

    @staticmethod
    def _session_elapsed_sec(session: Optional[SessionConfig], track_idx: int, track_elapsed: float) -> float:
        if not session or not session.tracks:
            return 0.0
        total = EStimPlayerApp._session_total_duration(session)
        clamped_idx = max(0, min(_to_int(track_idx, 0), len(session.tracks)))
        prior = sum(max(0.05, _to_float(t.duration, 0.05)) for t in session.tracks[:clamped_idx])
        cur_dur = (
            max(0.05, _to_float(session.tracks[clamped_idx].duration, 0.05))
            if clamped_idx < len(session.tracks)
            else 0.0
        )
        cur_sec = max(0.0, min(_to_float(track_elapsed, 0.0), cur_dur))
        return max(0.0, min(total, prior + cur_sec))

    @staticmethod
    def _track_progress_values(
        session: Optional[SessionConfig], track_idx: int, track_elapsed: float
    ) -> tuple[float, float]:
        if not session or not session.tracks:
            return 0.0, 0.0
        clamped_idx = max(0, min(_to_int(track_idx, 0), len(session.tracks) - 1))
        dur = max(0.05, _to_float(session.tracks[clamped_idx].duration, 0.05))
        elapsed = max(0.0, min(_to_float(track_elapsed, 0.0), dur))
        return elapsed, dur

    def _set_session_progress_ui(
        self,
        elapsed_sec: float,
        total_sec: float,
        track_mode: bool = False,
        track_elapsed_sec: float = 0.0,
        track_dur_sec: float = 0.0,
    ):
        if not hasattr(self, "session_progress") or not hasattr(self, "lbl_session_progress"):
            return
        if track_mode:
            safe_dur = max(0.0, _to_float(track_dur_sec, 0.0))
            safe_el = max(0.0, min(_to_float(track_elapsed_sec, 0.0), safe_dur)) if safe_dur > 0.0 else 0.0
            ratio = (safe_el / safe_dur) if safe_dur > 0.0 else 0.0
            self.session_progress.set(max(0.0, min(1.0, ratio)))
            self.lbl_session_progress.configure(
                text=f"{self._t('track_progress_label')} {_format_mm_ss(safe_el)} / {_format_mm_ss(safe_dur)}"
            )
            return

        safe_total = max(0.0, _to_float(total_sec, 0.0))
        safe_elapsed = max(0.0, min(_to_float(elapsed_sec, 0.0), safe_total)) if safe_total > 0.0 else 0.0
        ratio = (safe_elapsed / safe_total) if safe_total > 0.0 else 0.0
        self.session_progress.set(max(0.0, min(1.0, ratio)))
        self.lbl_session_progress.configure(
            text=f"{self._t('session_progress_label')} {_format_mm_ss(safe_elapsed)} / {_format_mm_ss(safe_total)}"
        )

    def _refresh_session_progress_from_state(self):
        with self._lock:
            session = self.session
            t_idx = _to_int(self.current_track_idx, 0)
            t_el = _to_float(self.track_elapsed, 0.0)
            track_mode = self.loop_mode == "track"
        total_sec = self._session_total_duration(session)
        elapsed_sec = self._session_elapsed_sec(session, t_idx, t_el)
        tr_el, tr_dur = self._track_progress_values(session, t_idx, t_el)
        self._set_session_progress_ui(
            elapsed_sec,
            total_sec,
            track_mode=track_mode,
            track_elapsed_sec=tr_el,
            track_dur_sec=tr_dur,
        )

    def _apply_detail_box_vol_lines(self):
        box = getattr(self, "detail_box", None)
        if box is None:
            return
        try:
            if not box.winfo_exists():
                return
            cur = box.get("1.0", "end-1c")
            if "Vol L:" not in cur and "Vol R:" not in cur:
                return
            l_str = getattr(self, "_last_detail_vol_l", "  0.00")
            r_str = getattr(self, "_last_detail_vol_r", "  0.00")
            out_lines = []
            for ln in cur.splitlines():
                s = ln.lstrip()
                if s.startswith("Vol L:"):
                    out_lines.append(f"  Vol L: {l_str}")
                elif s.startswith("Vol R:"):
                    out_lines.append(f"  Vol R: {r_str}")
                else:
                    out_lines.append(ln)
            new_txt = "\n".join(out_lines)
            if new_txt != cur:
                box.configure(state="normal")
                box.delete("1.0", "end")
                box.insert("1.0", new_txt)
                box.configure(state="disabled")
        except Exception:
            pass

    def _active_vol_caps_pct(self) -> tuple[float, float]:
        tr = getattr(self, "current_track", None) or getattr(self, "_current_track", None)
        if tr is None:
            session = getattr(self, "session", None)
            tracks = getattr(session, "tracks", None) or []
            idx = int(getattr(self, "current_track_idx", 0) or 0)
            if 0 <= idx < len(tracks):
                tr = tracks[idx]
        subs = getattr(tr, "subtracks", None) or []
        cap_l = _normalize_vol_cap_pct(getattr(subs[0], "vol_cap_pct", 100.0)) if len(subs) > 0 else 100.0
        cap_r = _normalize_vol_cap_pct(getattr(subs[1], "vol_cap_pct", 100.0)) if len(subs) > 1 else cap_l
        return cap_l, cap_r

    def _reset_detail_vol_cache(self):
        self._last_detail_vol_l = "  0.00"
        self._last_detail_vol_r = "  0.00"

    def _sync_detail_box_lr_vol(self, left_pct: float, right_pct: float):
        box = getattr(self, "detail_box", None)
        if box is None:
            return
        try:
            if not box.winfo_exists():
                return
            cur = box.get("1.0", "end-1c")
            if "Vol L:" not in cur and "Vol R:" not in cur:
                return
            l_v = max(0.0, min(100.0, _to_float(left_pct, 0.0)))
            r_v = max(0.0, min(100.0, _to_float(right_pct, 0.0)))
            # match FLAC Vol L/R to VU-meter using configurable FLAC_VOL_METER_FACTOR
            if (l_v > 0.0 or r_v > 0.0) and getattr(self, '_is_flac_active', lambda: False)():
                meter_gain = float(getattr(getattr(self, 'vu_meter', None), 'gain', 2.0))
                vol_factor = float(globals().get('FLAC_VOL_METER_FACTOR', 1.0))
                l_v = max(0.0, min(100.0, l_v * meter_gain * vol_factor))
                r_v = max(0.0, min(100.0, r_v * meter_gain * vol_factor))
            cap_l, cap_r = self._active_vol_caps_pct()
            l_v = min(l_v, cap_l)
            r_v = min(r_v, cap_r)
            cap_l, cap_r = self._active_vol_caps_pct()
            l_v = min(l_v, cap_l)
            r_v = min(r_v, cap_r)
            self._last_detail_vol_l = f"{l_v:6.2f}"
            self._last_detail_vol_r = f"{r_v:6.2f}"
            l_line = f"  Vol L: {self._last_detail_vol_l}"
            r_line = f"  Vol R: {self._last_detail_vol_r}"
            new_lines = []
            for ln in cur.splitlines():
                s = ln.lstrip()
                if s.startswith("Vol L:"):
                    new_lines.append(l_line)
                elif s.startswith("Vol R:"):
                    new_lines.append(r_line)
                else:
                    new_lines.append(ln)
            box.configure(state="normal")
            box.delete("1.0", "end")
            box.insert("1.0", "\n".join(new_lines))
            box.configure(state="disabled")
        except Exception:
            pass

    def _is_flac_active(self) -> bool:
        try:
            session = getattr(self, 'session', None)
            tracks = getattr(session, 'tracks', None) if session is not None else None
            t_idx = _to_int(getattr(self, 'current_track_idx', 0), 0)
            if isinstance(tracks, (list, tuple)) and 0 <= t_idx < len(tracks):
                ap = getattr(tracks[t_idx], 'audio_path', None)
                if isinstance(ap, str) and ap.lower().endswith('.flac'):
                    return True
            streamer = getattr(self, '_streamer', None) or getattr(self, 'streamer', None)
            if streamer is not None and getattr(streamer, 'is_flac', False):
                return True
            for attr in ('current_track_path', 'current_file', 'audio_path', '_current_audio_path', 'selected_file'):
                val = getattr(self, attr, None)
                if isinstance(val, str) and val.lower().endswith('.flac'):
                    return True
            track = getattr(self, 'current_track', None)
            for t_attr in ('filepath', 'file_path', 'path', 'audio_path', 'source'):
                t_val = getattr(track, t_attr, None) if track is not None else None
                if isinstance(t_val, str) and t_val.lower().endswith('.flac'):
                    return True
        except Exception:
            pass
        return False

    def _meter_tick(self):
        """Periodic UI timer on main thread without blocking audio."""
        with self._lock:
            playing = self.is_playing
            left_lvl, right_lvl = self._latest_meter_levels
            l_pct, r_pct = self._latest_lr_vol_pct
        if playing:
            self.vu_meter.set_levels(left_lvl, right_lvl)
            self._sync_detail_box_lr_vol(l_pct, r_pct)
        self.after(50, self._meter_tick)

    def _build_menu(self):
        menubar = tk.Menu(self)
        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(label=self._t("menu_open_session"), command=self.on_open_file)
        file_menu.add_command(label=self._t("menu_create_session"), command=self.open_session_creator)
        file_menu.add_separator()
        file_menu.add_command(
            label="Session als .json speichern..." if self.language == "de" else "Save Session as .json...",
            command=self.on_save_session_json,
        )
        file_menu.add_command(
            label="Aktuellen Track als .json speichern..." if self.language == "de" else "Save Current Track as .json...",
            command=self.on_save_track_json,
        )
        file_menu.add_separator()
        file_menu.add_command(label=self._t("menu_export_track"), command=self.on_export_track_flac)
        file_menu.add_command(label=self._t("menu_export_all_tracks"), command=self.on_export_all_tracks_flac)
        file_menu.add_command(label=self._t("menu_export_session"), command=self.on_export_session_flac)
        file_menu.add_separator()
        file_menu.add_command(label=self._t("menu_settings"), command=self.open_settings)
        file_menu.add_command(label=self._t("menu_about"), command=self.open_about)
        file_menu.add_separator()
        file_menu.add_command(label=self._t("menu_exit"), command=self.on_close)
        menubar.add_cascade(label=self._t("menu_file"), menu=file_menu)
        self.configure(menu=menubar)


    def _sync_editor_selection_on_stop(self, track_idx: int) -> None:
        tracks = getattr(self, "tracks", None) or []
        if not tracks:
            self.selected_track_idx = -1
            return
        idx = max(0, min(len(tracks) - 1, int(track_idx)))
        if getattr(self, "_syncing_track_selection", False):
            return
        self._syncing_track_selection = True
        try:
            self.selected_track_idx = idx
            # Passe den Widget-Aufruf an dein Track-List-Widget an:
            # z. B. Listbox: self.track_listbox.selection_clear(0, "end"); self.track_listbox.selection_set(idx); self.track_listbox.see(idx)
        finally:
            self._syncing_track_selection = False

    def open_about(self):
        with self._lock:
            lang = self.language
        AboutDialog(self, language=lang)

    def open_session_creator(self):
        with self._lock:
            cur_session = self.session
            cur_idx = _to_int(self.current_track_idx, 0)
        if cur_session and cur_session.tracks:
            cur_idx = max(0, min(cur_idx, len(cur_session.tracks) - 1))
        else:
            cur_idx = 0
        if hasattr(self, "on_stop_click") and not getattr(self, "_stopping_for_editor", False):
            self._stopping_for_editor = True
            try:
                self.on_stop_click(reset_track=False)
            finally:
                self._stopping_for_editor = False
        self._session_creator_dialog = SessionCreatorDialog(self, base_session=cur_session, initial_track_idx=cur_idx)

    def _bind_track_button_events(self, btn: ctk.CTkButton, idx: int):
        btn.unbind("<Double-Button-1>")
        with self._lock:
            use_double_click = bool(self.start_on_double_click)
        if use_double_click:
            btn.configure(command=lambda i=idx: self.select_track_only(i))
            btn.bind("<Double-Button-1>", lambda _e, i=idx: self.select_and_play_track(i))
        else:
            btn.configure(command=lambda i=idx: self.select_and_play_track(i))

    def _rebind_track_buttons(self):
        for idx, btn in enumerate(self.track_buttons):
            if btn.winfo_exists():
                self._bind_track_button_events(btn, idx)

    def _reset_track_scroll(self, preserve_if_selected: bool = False):
        if preserve_if_selected and getattr(self, "_selected_idx", 0) > 0:
            return
        """Scrolls the track list back to the top when loading a session."""
        def _do_reset():
            if not hasattr(self, "track_list_frame"):
                return
            try:
                self.track_list_frame.update_idletasks()
                canvas = getattr(self.track_list_frame, "_parent_canvas", None)
                if canvas is not None:
                    canvas.yview_moveto(0.0)
            except Exception:
                pass

        self.after(0, _do_reset)

    def _scroll_track_into_view(self, idx: int):
        """Scrolls the track list so track `idx` is visible."""
        if not (0 <= idx < len(self.track_buttons)):
            return

        def _do_scroll():
            if not (0 <= idx < len(self.track_buttons)):
                return
            btn = self.track_buttons[idx]
            try:
                if not btn.winfo_exists():
                    return
                self.track_list_frame.update_idletasks()
                canvas = getattr(self.track_list_frame, "_parent_canvas", None)
                if canvas is None:
                    return
                bbox = canvas.bbox("all")
                if not bbox:
                    return
                total_h = float(bbox[3] - bbox[1])
                view_h = float(canvas.winfo_height())
                if total_h <= view_h or total_h <= 0.0:
                    canvas.yview_moveto(0.0)
                    return

                btn_y = float(btn.winfo_y())
                btn_h = float(btn.winfo_height())
                cur_top = float(canvas.canvasy(0))
                cur_bottom = cur_top + view_h

                margin = max(8.0, btn_h * 0.5)
                if btn_y < cur_top + margin:
                    target_top = max(0.0, btn_y - margin)
                    canvas.yview_moveto(target_top / total_h)
                elif (btn_y + btn_h) > (cur_bottom - margin):
                    target_top = max(0.0, min(total_h - view_h, (btn_y + btn_h + margin) - view_h))
                    canvas.yview_moveto(target_top / total_h)
            except Exception:
                pass

        self.after(0, _do_scroll)

    def load_session_direct(self, session: SessionConfig, preferred_track_idx: int = 0):
        self.on_stop_click(reset_track=False)
        target_idx = preferred_track_idx if (0 <= preferred_track_idx < len(session.tracks)) else 0
        sess_scale = _to_float(getattr(session, "meter_scale", DEFAULT_AUDIO_METER_SCALE), DEFAULT_AUDIO_METER_SCALE)
        with self._lock:
            self.synth.set_meter_scale(sess_scale)
        with self._lock:
            self.session = session
            self.current_track_idx = target_idx
            self.track_elapsed = 0.0
            self._seek_requested = False
            self._gapless_transition = False
            self._latest_meter_levels = (0.0, 0.0)

        total_sec = self._session_total_duration(session)
        kind_label = self._t("kind_playlist") if session.is_playlist else self._t("kind_tracks")
        self.lbl_session.configure(
            text=self._t(
                "session_header",
                name=session.name,
                count=len(session.tracks),
                kind=kind_label,
                total=_format_mm_ss(total_sec),
            )
        )

        for btn in self.track_buttons:
            btn.destroy()
        self.track_buttons.clear()

        for idx, tr in enumerate(session.tracks):
            dur = max(0.05, _to_float(tr.duration, 0.05))
            btn = ctk.CTkButton(
                master=self.track_list_frame,
                text=f"{idx + 1:02d} | {tr.name} ({dur:.1f}s)",
                anchor="w",
                fg_color=("gray75", "gray25"),
            )
            self._bind_track_button_events(btn, idx)
            btn.pack(fill="x", padx=4, pady=2)
            self.track_buttons.append(btn)

        self._highlight_track(target_idx, scroll_into_view=False)
        self._reset_track_scroll(preserve_if_selected=True)
        self._update_details(target_idx)
        self._set_seek_ui(0.0)
        self._refresh_session_progress_from_state()
        self.lbl_status.configure(text=self._t("status_loaded", filename=session.name))

    def _apply_language_to_ui(self):
        self.title(self._t("app_title"))
        self._build_menu()
        self.btn_open.configure(text=self._t("btn_open_session"))
        self.btn_create.configure(text=self._t("btn_create_session"))
        self.btn_play.configure(text=self._t("btn_start"))
        self.btn_pause.configure(text=self._t("btn_pause"))
        self.btn_stop.configure(text=self._t("btn_stop"))

        with self._lock:
            mode_key = self.loop_mode
            t_idx = _to_int(self.current_track_idx, 0)
            session = self.session

        self.loop_switch.configure(values=self._loop_display_values())
        self.loop_switch.set(self._loop_key_to_display(mode_key))
        _ctk6_sync_dark_panels(self)
        self.after(120, lambda: _ctk6_sync_dark_panels(self))
        self.track_list_frame.configure(label_text=self._t("tracks_label"))
        self._refresh_session_progress_from_state()

        if session:
            total_sec = self._session_total_duration(session)
            kind_label = self._t("kind_playlist") if session.is_playlist else self._t("kind_tracks")
            self.lbl_session.configure(
                text=self._t(
                    "session_header",
                    name=session.name,
                    count=len(session.tracks),
                    kind=kind_label,
                    total=_format_mm_ss(total_sec),
                )
            )
            self._update_details(t_idx)
        else:
            self.lbl_session.configure(text=self._t("no_session_loaded"))

    def _current_window_size(self) -> tuple[int, int]:
        w = self.winfo_width() if self.winfo_width() > 1 else 900
        h = self.winfo_height() if self.winfo_height() > 1 else 620
        return w, h

    def _persist_current_settings(self, min_interval_sec: float = 0.0) -> str:
        now = time.monotonic()
        if min_interval_sec > 0.0 and (now - self._last_settings_save) < min_interval_sec:
            return get_settings_path()
        self._last_settings_save = now
        w, h = self._current_window_size()
        with self._lock:
            vol = _to_float(self.master_vol, 0.7)
            pan = max(-1.0, min(1.0, _to_float(self.pan, 0.0)))
            mode = self.loop_mode
            lang = self.language
            exp_pct = self.export_vol_pct
            c_w = max(740, _to_int(self.creator_width, 860))
            c_h = max(520, _to_int(self.creator_height, 620))
            self.settings_width = max(560, _to_int(getattr(self, "settings_width", 680), 680))
            self.settings_height = max(440, _to_int(getattr(self, "settings_height", 465), 465))
            s_w = max(560, _to_int(getattr(self, "settings_width", 680), 680))
            s_h = max(440, _to_int(getattr(self, "settings_height", 465), 465))
            start_dc = bool(self.start_on_double_click)
        return save_settings(
            w,
            h,
            self.last_dir,
            vol,
            mode,
            self.last_session,
            0,
            pan=pan,
            language=lang,
            export_vol_pct=exp_pct,
            creator_width=c_w,
            creator_height=c_h,
            settings_width=s_w,
            settings_height=s_h,
            start_on_double_click=start_dc,
            gate_allass2_smrtstim4=bool(getattr(self, "gate_allass2_smrtstim4", False)),
            icon_path=getattr(self, "icon_path", ""),
        )

    def on_close(self):
        self._persist_current_settings()
        self.on_stop_click(reset_track=False)
        self.destroy()

    def open_settings(self):
        w, h = self._current_window_size()
        with self._lock:
            vol = _to_float(self.master_vol, 0.7)
            lang = self.language
            exp_pct = self.export_vol_pct
            start_dc = bool(self.start_on_double_click)
        SettingsDialog(
            self,
            w,
            h,
            self.last_dir,
            vol,
            language=lang,
            export_vol_pct=exp_pct,
            start_on_double_click=start_dc,
            icon_path=getattr(self, "icon_path", ""),
        )

    def apply_and_save_settings(
        self,
        width: int,
        height: int,
        last_dir: str,
        master_vol: float,
        language: Optional[str] = None,
        export_vol_pct: Optional[int] = None,
        start_on_double_click: Optional[bool] = None,
        gate_allass2_smrtstim4: Optional[bool] = None,
        icon_path: Optional[str] = None,
    ) -> str:
        self.last_dir = last_dir
        new_lang = language if (language in VALID_LANGUAGES) else self.language
        with self._lock:
            self.master_vol = float(max(0.0, min(1.0, _to_float(master_vol, 0.7))))
            pan = max(-1.0, min(1.0, _to_float(self.pan, 0.0)))
            mode = self.loop_mode
            self.language = new_lang
            self.export_vol_pct = (
                max(0, min(200, _to_int(export_vol_pct, 70)))
                if (export_vol_pct is not None and not isinstance(export_vol_pct, bool))
                else None
            )
            if start_on_double_click is not None:
                self.start_on_double_click = bool(start_on_double_click)
            if gate_allass2_smrtstim4 is not None:
                self.gate_allass2_smrtstim4 = bool(gate_allass2_smrtstim4)
                globals()["_ACTIVE_GATE_ALLASS2_SMRTSTIM4"] = bool(self.gate_allass2_smrtstim4)
            if icon_path is not None:
                self.icon_path = str(icon_path).strip()
            exp_pct = self.export_vol_pct
            c_w = max(740, _to_int(self.creator_width, 860))
            c_h = max(520, _to_int(self.creator_height, 620))
            start_dc = bool(self.start_on_double_click)
        self.slider_vol.set(self.master_vol)
        self.lbl_vol.configure(text=f"Vol: {int(round(self.master_vol * 100))}%")
        self.geometry(f"{_to_int(width, 900)}x{_to_int(height, 620)}")
        self._apply_language_to_ui()
        self._rebind_track_buttons()
        s_w = max(560, _to_int(getattr(self, "settings_width", 680), 680))
        s_h = max(440, _to_int(getattr(self, "settings_height", 465), 465))
        saved_path = save_settings(
            width,
            height,
            self.last_dir,
            self.master_vol,
            mode,
            self.last_session,
            0,
            pan=pan,
            language=self.language,
            export_vol_pct=exp_pct,
            creator_width=c_w,
            creator_height=c_h,
            settings_width=s_w,
            settings_height=s_h,
            start_on_double_click=start_dc,
            gate_allass2_smrtstim4=bool(getattr(self, "gate_allass2_smrtstim4", False)),
            icon_path=getattr(self, "icon_path", ""),
        )
        self.load_app_icon()
        if hasattr(self, "lbl_status"):
            self.lbl_status.configure(text=self._t("status_settings_saved", path=saved_path))
        return saved_path

    def _ask_export_volume(self, current_vol: float) -> Optional[tuple[float, int]]:
        """Uses configured export_vol_pct directly if set; otherwise asks via dialog."""
        with self._lock:
            saved_exp = self.export_vol_pct

        base_vol = max(1e-6, _to_float(current_vol, 0.7))

        if saved_exp is not None and not isinstance(saved_exp, bool):
            pct_int = max(0, min(200, _to_int(saved_exp, 70)))
            gain = (pct_int / 100.0) / base_vol
            return gain, pct_int

        cur_pct = int(round(max(0.0, min(1.0, base_vol)) * 100))
        dlg = ctk.CTkInputDialog(
            title=self._t("export_vol_title"),
            text=self._t("export_vol_prompt", cur_pct=cur_pct),
        )
        raw = dlg.get_input()
        if raw is None:
            return None
        pct_val = max(0.0, min(200.0, _to_float(raw, float(cur_pct))))
        pct_int = int(round(pct_val))
        with self._lock:
            self.export_vol_pct = pct_int
        self._persist_current_settings()
        target_vol = pct_val / 100.0
        gain = target_vol / base_vol
        return gain, pct_int

    def _set_seek_ui(self, ratio: float):
        clamped = max(0.0, min(1.0, _to_float(ratio, 0.0)))
        if getattr(self, "progress", None) is not None:
            self.progress.set(clamped)
        self._syncing_seek_slider = True
        try:
            self.slider_seek.set(clamped)
        finally:
            self._syncing_seek_slider = False

    def on_seek_change(self, val: float):
        if self._syncing_seek_slider:
            return
        clamped = max(0.0, min(1.0, _to_float(val, 0.0)))
        if getattr(self, "progress", None) is not None:
            self.progress.set(clamped)
        with self._lock:
            session = self.session
            t_idx = _to_int(self.current_track_idx, 0)
            playing = self.is_playing
            mode = self.loop_mode

        if not session or not (0 <= t_idx < len(session.tracks)):
            return

        track = session.tracks[t_idx]
        dur = max(0.05, _to_float(track.duration, 0.05))
        target_sec = clamped * dur

        with self._lock:
            self.track_elapsed = target_sec
            self._seek_requested = True
            self._gapless_transition = False

        self._set_session_progress_ui(
            self._session_elapsed_sec(session, t_idx, target_sec),
            self._session_total_duration(session),
            track_mode=(mode == "track"),
            track_elapsed_sec=target_sec,
            track_dur_sec=dur,
        )

        loop_suffix = self._t("status_loop_suffix", mode=self._loop_key_to_display(mode)) if mode != "off" else ""
        state_prefix = self._t("status_seeking_track") if playing else self._t("status_position_set")
        self.lbl_status.configure(
            text=self._t(
                "status_track_pos",
                prefix=state_prefix,
                idx=t_idx,
                name=track.name,
                cur=target_sec,
                dur=dur,
                loop=loop_suffix,
            )
        )

    def on_export_track_flac(self):
        if self.is_exporting:
            self.lbl_status.configure(text=self._t("status_export_running"))
            return
        if not self.session or not self.session.tracks:
            self.lbl_status.configure(text=self._t("status_no_session_track"))
            return

        with self._lock:
            t_idx = _to_int(self.current_track_idx, 0)
            vol = _to_float(self.master_vol, 0.7)
            pan = max(-1.0, min(1.0, _to_float(self.pan, 0.0)))

        vol_choice = self._ask_export_volume(vol)
        if vol_choice is None:
            return
        export_gain, export_pct = vol_choice

        if not (0 <= t_idx < len(self.session.tracks)):
            t_idx = 0
        track = self.session.tracks[t_idx]

        session_dir = get_session_export_dir(self.last_dir, self.session.name)
        default_name = f"{t_idx:02d}_{sanitize_filename(track.name)}.flac"
        target_path = filedialog.asksaveasfilename(
            parent=self,
            title=self._t("dialog_save_track_title"),
            initialdir=session_dir,
            initialfile=default_name,
            defaultextension=".flac",
            filetypes=[(self._t("filter_flac"), "*.flac"), (self._t("filter_all_files"), "*.*")],
        )
        if not target_path:
            return

        abs_target = os.path.abspath(target_path)
        if not abs_target.lower().endswith(".flac"):
            abs_target += ".flac"
        if os.path.dirname(abs_target) == os.path.abspath(self.last_dir):
            abs_target = os.path.join(session_dir, os.path.basename(abs_target))

        self.last_dir = os.path.dirname(os.path.dirname(abs_target)) or os.path.dirname(abs_target)
        self._persist_current_settings()
        self._start_flac_export_thread(
            [track],
            abs_target,
            vol,
            pan,
            label=f"Track {t_idx + 1:02d}: {track.name}",
            export_gain=export_gain,
            export_pct=export_pct,
        )

    def on_export_all_tracks_flac(self):
        if self.is_exporting:
            self.lbl_status.configure(text=self._t("status_export_running"))
            return
        if not self.session or not self.session.tracks:
            self.lbl_status.configure(text=self._t("status_no_session_batch"))
            return

        with self._lock:
            vol = _to_float(self.master_vol, 0.7)
            pan = max(-1.0, min(1.0, _to_float(self.pan, 0.0)))

        vol_choice = self._ask_export_volume(vol)
        if vol_choice is None:
            return
        export_gain, export_pct = vol_choice

        base_start_dir = self.last_dir if os.path.isdir(self.last_dir) else os.path.expanduser("~")
        chosen_base_dir = filedialog.askdirectory(
            parent=self,
            title=self._t("dialog_select_base_dir"),
            initialdir=base_start_dir,
            mustexist=True,
        )
        if not chosen_base_dir:
            return

        abs_base_dir = os.path.abspath(chosen_base_dir)
        session_folder_name = sanitize_filename(self.session.name)
        if os.path.basename(abs_base_dir) == session_folder_name:
            session_dir = abs_base_dir
            self.last_dir = os.path.dirname(abs_base_dir) or abs_base_dir
        else:
            session_dir = get_session_export_dir(abs_base_dir, self.session.name)
            self.last_dir = abs_base_dir

        os.makedirs(session_dir, exist_ok=True)
        self._persist_current_settings()
        self._start_batch_flac_export_thread(
            list(self.session.tracks), session_dir, vol, pan, export_gain=export_gain, export_pct=export_pct
        )

    def on_export_session_flac(self):
        if self.is_exporting:
            self.lbl_status.configure(text=self._t("status_export_running"))
            return
        if not self.session or not self.session.tracks:
            self.lbl_status.configure(text=self._t("status_no_session_session"))
            return

        with self._lock:
            vol = _to_float(self.master_vol, 0.7)
            pan = max(-1.0, min(1.0, _to_float(self.pan, 0.0)))

        vol_choice = self._ask_export_volume(vol)
        if vol_choice is None:
            return
        export_gain, export_pct = vol_choice

        session_dir = get_session_export_dir(self.last_dir, self.session.name)
        default_name = f"{sanitize_filename(self.session.name)}_session.flac"
        target_path = filedialog.asksaveasfilename(
            parent=self,
            title=self._t("dialog_save_session_title"),
            initialdir=session_dir,
            initialfile=default_name,
            defaultextension=".flac",
            filetypes=[(self._t("filter_flac"), "*.flac"), (self._t("filter_all_files"), "*.*")],
        )
        if not target_path:
            return

        abs_target = os.path.abspath(target_path)
        if not abs_target.lower().endswith(".flac"):
            abs_target += ".flac"
        if os.path.dirname(abs_target) == os.path.abspath(self.last_dir):
            abs_target = os.path.join(session_dir, os.path.basename(abs_target))

        self.last_dir = os.path.dirname(os.path.dirname(abs_target)) or os.path.dirname(abs_target)
        self._persist_current_settings()
        self._start_flac_export_thread(
            list(self.session.tracks),
            abs_target,
            vol,
            pan,
            label=f"Session: {self.session.name}",
            export_gain=export_gain,
            export_pct=export_pct,
        )

    def _start_batch_flac_export_thread(
        self,
        tracks: List[TrackConfig],
        session_dir: str,
        master_vol: float,
        pan: float = 0.0,
        export_gain: float = 1.0,
        export_pct: int = 70,
    ):
        self.is_exporting = True
        total = len(tracks)
        total_dur_sec = sum(max(0.05, _to_float(t.duration, 0.05)) for t in tracks)
        done_dur_sec = 0.0
        lang_snap = self.language
        self._set_seek_ui(0.0)
        self._set_session_progress_ui(0.0, total_dur_sec)
        self.lbl_status.configure(text=self._t("status_batch_start", total=total, pct=export_pct, dir=session_dir))

        def _worker():
            nonlocal done_dur_sec
            try:
                for idx, track in enumerate(tracks, start=1):
                    out_name = f"{idx - 1:02d}_{sanitize_filename(track.name)}.flac"
                    out_path = os.path.join(session_dir, out_name)
                    audio = render_tracks_stereo(
                        [track],
                        self.sample_rate,
                        master_vol,
                        pan=pan,
                        lang=lang_snap,
                        export_gain=export_gain,
                        session=getattr(self, "session", None),
                    )
                    write_flac_file(out_path, audio, self.sample_rate, lang=lang_snap)
                    done_dur_sec += max(0.05, _to_float(track.duration, 0.05))
                    ratio = idx / max(1, total)
                    s_done = done_dur_sec
                    self.after(
                        0,
                        lambda r=ratio, i=idx, n=total, fn=out_name, p=export_pct, sd=s_done, st=total_dur_sec: (
                            self._set_seek_ui(r),
                            self._set_session_progress_ui(sd, st),
                            self.lbl_status.configure(
                                text=self._t("status_batch_progress", idx=i, total=n, pct=p, filename=fn)
                            ),
                        ),
                    )
            except Exception as exc:
                self.after(
                    0,
                    lambda e=exc: self.lbl_status.configure(text=self._t("status_batch_failed", error=e)),
                )
            else:
                self.after(
                    0,
                    lambda d=session_dir, n=total, st=total_dur_sec: (
                        self._set_session_progress_ui(st, st),
                        self.lbl_status.configure(text=self._t("status_batch_done", total=n, dir=d)),
                    ),
                )
            finally:
                self.after(0, lambda: setattr(self, "is_exporting", False))

        threading.Thread(target=_worker, daemon=True).start()

    def _start_flac_export_thread(
        self,
        tracks: List[TrackConfig],
        target_path: str,
        master_vol: float,
        pan: float,
        label: str,
        export_gain: float = 1.0,
        export_pct: int = 70,
    ):
        self.is_exporting = True
        lang_snap = self.language
        self.lbl_status.configure(text=self._t("status_exporting_single", label=label, pct=export_pct))

        def _worker():
            try:
                audio = render_tracks_stereo(
                    tracks,
                    self.sample_rate,
                    master_vol,
                    pan=pan,
                    lang=lang_snap,
                    export_gain=export_gain,
                    session=getattr(self, "session", None),
                )
                write_flac_file(target_path, audio, self.sample_rate, lang=lang_snap)
            except Exception as exc:
                self.after(
                    0,
                    lambda e=exc: self.lbl_status.configure(text=self._t("status_export_failed", error=e)),
                )
            else:
                self.after(
                    0,
                    lambda p=target_path: self.lbl_status.configure(
                        text=self._t("status_export_saved", filename=os.path.basename(p), path=p)
                    ),
                )
            finally:
                self.after(0, lambda: setattr(self, "is_exporting", False))

        threading.Thread(target=_worker, daemon=True).start()

    @staticmethod
    def _patch_scrollable_wheel_safety(scrollable: ctk.CTkScrollableFrame):
        """Prevents AttributeError ('str' object has no attribute 'master') on invalid event.widget."""
        orig_wheel_all = scrollable._mouse_wheel_all
        orig_check_valid = scrollable._check_if_valid_scroll

        def _is_real_widget(candidate) -> bool:
            if candidate is None or isinstance(candidate, str):
                return False
            if not hasattr(candidate, "master") or not hasattr(candidate, "winfo_exists"):
                return False
            try:
                return bool(candidate.winfo_exists())
            except Exception:
                return False

        def _safe_check_if_valid_scroll(widget):
            if not _is_real_widget(widget):
                return False
            return orig_check_valid(widget)

        def _safe_mouse_wheel_all(event):
            w = getattr(event, "widget", None)
            if not _is_real_widget(w):
                return
            return orig_wheel_all(event)

        scrollable._check_if_valid_scroll = _safe_check_if_valid_scroll
        scrollable._mouse_wheel_all = _safe_mouse_wheel_all

    def _build_ui(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        top_frame = ctk.CTkFrame(master=self)
        top_frame.grid(row=0, column=0, padx=16, pady=(16, 8), sticky="ew")
        top_frame.grid_columnconfigure(2, weight=1)

        self.btn_open = ctk.CTkButton(
            master=top_frame, text=self._t("btn_open_session"), command=self.on_open_file
        )
        self.btn_open.grid(row=0, column=0, padx=(10, 5), pady=10)

        self.btn_create = ctk.CTkButton(
            master=top_frame, text=self._t("btn_create_session"), command=self.open_session_creator
        )
        self.btn_create.grid(row=0, column=1, padx=5, pady=10)

        self.lbl_session = ctk.CTkLabel(
            master=top_frame,
            text=self._t("no_session_loaded"),
            anchor="w",
            font=ctk.CTkFont(size=14, weight="bold"),
        )
        self.lbl_session.grid(row=0, column=2, padx=10, pady=10, sticky="ew")

        ctrl_frame = ctk.CTkFrame(master=self)
        ctrl_frame.grid(row=1, column=0, padx=16, pady=8, sticky="ew")
        ctrl_frame.grid_columnconfigure(4, weight=1)

        self.btn_play = ctk.CTkButton(
            master=ctrl_frame, text=self._t("btn_start"), width=86, command=self.on_start_click
        )
        self.btn_play.grid(row=0, column=0, rowspan=2, padx=(10, 5), pady=10)

        self.btn_pause = ctk.CTkButton(
            master=ctrl_frame, text=self._t("btn_pause"), width=86, command=self.on_pause_click
        )
        self.btn_pause.grid(row=0, column=1, rowspan=2, padx=5, pady=10)

        self.btn_stop = ctk.CTkButton(
            master=ctrl_frame, text=self._t("btn_stop"), width=86, command=self.on_stop_click
        )
        self.btn_stop.grid(row=0, column=2, rowspan=2, padx=5, pady=10)

        self.loop_switch = ctk.CTkSegmentedButton(
            master=ctrl_frame,
            values=self._loop_display_values(),
            command=self.on_loop_change,
        )
        self.loop_switch.set(self._loop_key_to_display(self.loop_mode))
        self.loop_switch.grid(row=0, column=3, rowspan=2, padx=(10, 8), pady=10)

        initial_vol_pct = int(round(self.master_vol * 100))
        self.lbl_vol = ctk.CTkLabel(master=ctrl_frame, text=f"Vol: {initial_vol_pct}%", width=72, anchor="e")
        self.lbl_vol.grid(row=0, column=4, padx=(4, 4), pady=(8, 2), sticky="e")

        self.slider_vol = ctk.CTkSlider(master=ctrl_frame, from_=0.0, to=1.0, width=120, command=self.on_vol_change)
        self.slider_vol.set(self.master_vol)
        self.slider_vol.bind("<ButtonRelease-1>", self.on_vol_release)
        self.slider_vol.grid(row=0, column=5, padx=(0, 14), pady=(8, 2))

        self.lbl_pan = ctk.CTkLabel(master=ctrl_frame, text=_format_pan_label(self.pan), width=72, anchor="e")
        self.lbl_pan.grid(row=1, column=4, padx=(4, 4), pady=(2, 8), sticky="e")

        self.slider_pan = CenterBalanceSlider(
            ctrl_frame,
            from_=-1.0,
            to=1.0,
            width=120,
            height=20,
            command=self.on_pan_change,
        )
        self.slider_pan.set(self.pan)
        self.slider_pan.bind("<ButtonRelease-1>", self.on_pan_release)
        self.slider_pan.bind("<Double-Button-1>", self.on_pan_reset)
        self.slider_pan.grid(row=1, column=5, padx=(0, 20), pady=(2, 8))

        self.vu_meter = StereoVuMeter(ctrl_frame, width=230, height=68, gain=2.0)
        self.vu_meter.grid(row=0, column=6, rowspan=2, padx=(18, 16), pady=6)


        main_frame = ctk.CTkFrame(master=self)
        main_frame.grid(row=2, column=0, padx=16, pady=8, sticky="nsew")
        main_frame.grid_columnconfigure(0, weight=1)
        main_frame.grid_columnconfigure(1, weight=1)
        main_frame.grid_rowconfigure(0, weight=1)

        self.track_list_frame = ctk.CTkScrollableFrame(master=main_frame, label_text=self._t("tracks_label"))
        self.track_list_frame.grid(row=0, column=0, padx=(10, 6), pady=10, sticky="nsew")
        self._patch_scrollable_wheel_safety(self.track_list_frame)

        self.detail_box = ctk.CTkTextbox(master=main_frame, font=ctk.CTkFont(family="Consolas", size=12))
        self.detail_box.grid(row=0, column=1, padx=(6, 10), pady=10, sticky="nsew")
        self.detail_box.configure(state="disabled")

        prog_frame = ctk.CTkFrame(master=self)
        prog_frame.grid(row=3, column=0, padx=16, pady=(8, 16), sticky="ew")
        prog_frame.grid_columnconfigure(0, weight=1)

        if getattr(self, "progress", None) is not None:
            self.progress.set(0.0)
        self.slider_seek = ctk.CTkSlider(
            master=prog_frame, from_=0.0, to=1.0, number_of_steps=1000, command=self.on_seek_change
        )
        self.slider_seek.set(0.0)
        self.slider_seek.grid(row=0, column=0, padx=10, pady=(8, 4), sticky="ew")

        session_prog_row = ctk.CTkFrame(master=prog_frame, fg_color="transparent")
        session_prog_row.grid(row=1, column=0, padx=12, pady=(2, 4), sticky="ew")
        session_prog_row.grid_columnconfigure(1, weight=1)

        self.lbl_session_progress = ctk.CTkLabel(
            master=session_prog_row,
            text=f"{self._t('session_progress_label')} 0:00 / 0:00",
            font=ctk.CTkFont(size=12, weight="bold"),
            anchor="w",
        )
        self.lbl_session_progress.grid(row=0, column=0, padx=(0, 10), sticky="w")

        self.session_progress = ctk.CTkProgressBar(master=session_prog_row, height=10)
        self.session_progress.set(0.0)
        self.session_progress.grid(row=0, column=1, sticky="ew")

        self.lbl_status = ctk.CTkLabel(master=prog_frame, text=self._t("status_ready"), anchor="w")
        self.lbl_status.grid(row=2, column=0, padx=12, pady=(0, 10), sticky="ew")

        self.track_buttons: List[ctk.CTkButton] = []
        self.after(80, lambda: _ctk6_sync_dark_panels(self))
        self.after(320, lambda: _ctk6_sync_segmented_buttons(self))
        self.after(300, lambda: _ctk6_apply_progressbar_r0(self))

    def on_loop_change(self, mode_label: str):
        valid_key = self._loop_display_to_key(mode_label)
        with self._lock:
            self.loop_mode = valid_key
        self._persist_current_settings()
        self._refresh_session_progress_from_state()
        self.lbl_status.configure(text=self._t("status_loop_mode", mode=self._loop_key_to_display(valid_key)))

    def on_save_session_json(self):
        if not self.session:
            self.lbl_status.configure(text=self._t("status_no_session_session"))
            return
        start_dir = self.last_dir if os.path.isdir(self.last_dir) else os.path.expanduser("~")
        default_name = f"{sanitize_filename(self.session.name)}_session.json"
        target = filedialog.asksaveasfilename(
            parent=self,
            title="Session als .json speichern" if self.language == "de" else "Save Session as .json",
            initialdir=start_dir,
            initialfile=default_name,
            defaultextension=".json",
            filetypes=[("JSON Session / Track", "*.json"), (self._t("filter_all_files"), "*.*")],
        )
        if not target:
            return
        saved_fp = save_session_json(target, self.session)
        self.last_dir = os.path.dirname(saved_fp)
        self._persist_current_settings()
        msg = (
            f"Session gespeichert: {os.path.basename(saved_fp)} ({saved_fp})"
            if self.language == "de"
            else f"Session saved: {os.path.basename(saved_fp)} ({saved_fp})"
        )
        self.lbl_status.configure(text=msg)

    def on_save_track_json(self):
        if not self.session or not self.session.tracks:
            self.lbl_status.configure(text=self._t("status_no_session_track"))
            return
        with self._lock:
            t_idx = _to_int(self.current_track_idx, 0)
        if not (0 <= t_idx < len(self.session.tracks)):
            t_idx = 0
        track = self.session.tracks[t_idx]
        start_dir = self.last_dir if os.path.isdir(self.last_dir) else os.path.expanduser("~")
        default_name = f"{t_idx:02d}_{sanitize_filename(track.name)}.json"
        target = filedialog.asksaveasfilename(
            parent=self,
            title="Track als .json speichern" if self.language == "de" else "Save Track as .json",
            initialdir=start_dir,
            initialfile=default_name,
            defaultextension=".json",
            filetypes=[("JSON Session / Track", "*.json"), (self._t("filter_all_files"), "*.*")],
        )
        if not target:
            return
        saved_fp = save_track_json(
            target,
            track,
            session_name=self.session.name,
            creator=self.session.creator,
            meter_scale=getattr(self.session, "meter_scale", ALASS2_METER_SCALE),
        )
        self.last_dir = os.path.dirname(saved_fp)
        self._persist_current_settings()
        msg = (
            f"Track gespeichert: {os.path.basename(saved_fp)} ({saved_fp})"
            if self.language == "de"
            else f"Track saved: {os.path.basename(saved_fp)} ({saved_fp})"
        )
        self.lbl_status.configure(text=msg)

    def on_open_file(self):
        # Button für versteckte Dateien im Tk-Dateidialog aktivieren
        try:
            try:
                self.tk.call("tk_getOpenFile", "-foobarbaz")
            except tk.TclError:
                pass
            self.tk.call("set", "::tk::dialog::file::showHiddenBtn", "1")
            self.tk.call("set", "::tk::dialog::file::showHiddenVar", "0")
        except Exception:
            pass
        if hasattr(self, "on_stop_click") and not getattr(self, "_stopping_for_open_dialog", False):
            self._stopping_for_open_dialog = True
            try:
                self.on_stop_click(reset_track=False)
            finally:
                self._stopping_for_open_dialog = False
        start_dir = self.last_dir if os.path.isdir(self.last_dir) else os.path.expanduser("~")
        filepath = filedialog.askopenfilename(
            parent=self,
            title=self._t("dialog_open_title"),
            initialdir=start_dir,
            filetypes=[
                (
                    self._t("filter_all_supported"),
                    "*.json *.SmrtStm2 *.smrtstm2 *.SmrtStm4 *.essound *.alass2 *.flac *.m3u *.m3u8 *.xml *.seq *.sexp *.lisp",
                ),
                ("JSON Session / Track", "*.json"),
                (self._t("filter_flac"), "*.flac"),
                (self._t("filter_essound"), "*.essound"),
                (self._t("filter_alass2"), "*.alass2"),
                ("SmartStim2 Session", "*.SmrtStm2 *.smrtstm2"),
                (self._t("filter_smartstim"), "*.SmrtStm4 *.xml"),
                (self._t("filter_m3u"), "*.m3u *.m3u8"),
                (self._t("filter_all_files"), "*.*"),
            ],
        )
        if filepath:
            abs_fp = os.path.abspath(filepath)
            self.last_dir = os.path.dirname(abs_fp)
            self.last_session = abs_fp
            self._persist_current_settings()
            self.load_file(abs_fp, preferred_track_idx=0)

    def load_file(self, filepath: str, preferred_track_idx: Optional[int] = 0):
        self.on_stop_click(reset_track=False)
        abs_fp = os.path.abspath(filepath)
        try:
            session = load_session_or_playlist(abs_fp)
        except Exception as exc:
            self.lbl_status.configure(text=self._t("status_load_error", error=exc))
            return

        target_idx = 0 if preferred_track_idx is None else _to_int(preferred_track_idx, 0)
        if not (0 <= target_idx < len(session.tracks)):
            target_idx = 0

        sess_scale = _to_float(
            getattr(session, "meter_scale", _get_meter_scale_for_path(abs_fp)), _get_meter_scale_for_path(abs_fp)
        )
        session.meter_scale = sess_scale
        with self._lock:
            self.synth.set_meter_scale(sess_scale)

        self.last_session = abs_fp
        self.last_dir = os.path.dirname(abs_fp)
        self.last_track_idx = 0

        with self._lock:
            self.session = session
            self.current_track_idx = target_idx
            self.track_elapsed = 0.0
            self._seek_requested = False
            self._gapless_transition = False
            self._latest_meter_levels = (0.0, 0.0)

        self._persist_current_settings()

        total_sec = self._session_total_duration(session)
        kind_label = self._t("kind_playlist") if session.is_playlist else self._t("kind_tracks")
        self.lbl_session.configure(
            text=self._t(
                "session_header",
                name=session.name,
                count=len(session.tracks),
                kind=kind_label,
                total=_format_mm_ss(total_sec),
            )
        )

        for btn in self.track_buttons:
            btn.destroy()
        self.track_buttons.clear()

        for idx, tr in enumerate(session.tracks):
            dur = max(0.05, _to_float(tr.duration, 0.05))
            label = f"{idx + 1:02d} | {tr.name} ({dur:.1f}s)"
            btn = ctk.CTkButton(
                master=self.track_list_frame,
                text=label,
                anchor="w",
                fg_color=("gray75", "gray25"),
            )
            self._bind_track_button_events(btn, idx)
            btn.pack(fill="x", padx=4, pady=2)
            self.track_buttons.append(btn)

        self._highlight_track(target_idx, scroll_into_view=False)
        self._reset_track_scroll(preserve_if_selected=True)
        self._update_details(target_idx)
        self._set_seek_ui(0.0)
        self._refresh_session_progress_from_state()
        self.lbl_status.configure(text=self._t("status_loaded", filename=os.path.basename(abs_fp)))

    def _highlight_track(self, idx: int, scroll_into_view: bool = True):
        for i, btn in enumerate(self.track_buttons):
            if i == idx:
                btn.configure(fg_color=("#1f6aa5", "#1f6aa5"))
            else:
                btn.configure(fg_color=("gray75", "gray25"))
        if scroll_into_view:
            self._scroll_track_into_view(idx)

    def _update_details(self, idx: int):
        if not self.session or not (0 <= idx < len(self.session.tracks)):
            return
        tr = self.session.tracks[idx]
        dur = max(0.05, _to_float(tr.duration, 0.05))
        lines = [
            self._t("detail_track_header", index=tr.index, name=tr.name),
            self._t("detail_duration", dur=dur),
            "-" * 38,
        ]
        if tr.audio_path:
            exists_str = self._t("yes") if os.path.isfile(tr.audio_path) else self._t("no")
            lines.append(self._t("detail_source", path=tr.audio_path))
            lines.append(self._t("detail_exists", ans=exists_str))
            eff_ton, eff_toff = _resolve_allass2_smrtstim4_gate(
                bool(getattr(self, "gate_allass2_smrtstim4", False)),
                getattr(tr, "t_on", None),
                getattr(tr, "t_off", None),
                tr.audio_path,
                getattr(self.session, "source_path", ""),
                getattr(self.session, "format_name", ""),
                getattr(self.session, "name", ""),
                tr.name,
            )
            if eff_ton is not None or eff_toff is not None:
                lines.append(f"  Gate:      TOn={eff_ton}s, TOff={eff_toff}s")
        else:
            for st in tr.subtracks:
                wave_k = _normalize_wave_type(getattr(st, "wave_type", "sine"), "sine")
                lfo_wave_k = _normalize_wave_type(getattr(st, "lfo_wave_type", wave_k), wave_k)
                lines.append(self._t("detail_subtrack", index=st.index))
                _smix = max(0.0, min(0.9, _to_float(getattr(st, "sine_mix", 0.0), 0.0)))
                _wave_disp = (
                    ("Sine/Square" if self.language == "en" else "Sinus/Rechteck")
                    if _smix > 0.0
                    else _wave_key_to_display(wave_k, self.language)
                )
                lines.append(self._t("detail_wave", wave=_wave_disp))
                lines.append(self._t("detail_lfo_wave", wave=_wave_key_to_display(lfo_wave_k, self.language)))
                lines.append(f"  BF (Hz):   {st.bf if st.bf is not None else '-'}")
                if _smix > 0.0:
                    _spct = int(round(_smix * 100))
                    lines.append(f"  Mix:       Sine {_spct}% / Square {100 - _spct}%")
                lines.append(f"  Vol / C:   {st.vol} / {st.vol_c}")
                _cap_pct = _normalize_vol_cap_pct(getattr(st, "vol_cap_pct", 100.0))
                if _cap_pct < 99.9:
                    lines.append(f"  Max-Vol:   {_fmt_num(_cap_pct)}%")
                if _to_float(st.vol_ramp_sec, 0.0) > 0.0:
                    lines.append(f"  Ramp->100: {_fmt_num(_to_float(st.vol_ramp_sec, 0.0))}s")
                eff_ton, eff_toff = st.t_on, st.t_off
                eff_ton, eff_toff = _resolve_allass2_smrtstim4_gate(
                    bool(getattr(self, "gate_allass2_smrtstim4", False)),
                    eff_ton,
                    eff_toff,
                    tr.audio_path,
                    getattr(self.session, "source_path", ""),
                    getattr(self.session, "format_name", ""),
                    getattr(self.session, "name", ""),
                    tr.name,
                )
                if eff_ton is not None or eff_toff is not None:
                    _att_val = _to_float(getattr(st, "t_att", 0.0), 0.0)
                    _att_txt = f", Tatt={_fmt_num(_att_val)}s" if abs(_att_val) > 1e-9 else ""
                    lines.append(f"  Gate:      TOn={eff_ton}s, TOff={eff_toff}s{_att_txt}")
                if st.bfm_act:
                    lines.append(f"  BFM:       MF={st.bfm_mf} Hz, MD={st.bfm_md}")
                if st.pam_act:
                    lines.append(f"  PAM:       MF={st.pam_mf} Hz, MD={st.pam_md}")
                lines.append("")

        audio_ext = os.path.splitext(tr.audio_path or "")[1].lower()
        if audio_ext in (".flac", ".wav", ".ogg"):
            lines.append("")
        lines.append("  Vol L:   0.00")
        lines.append("  Vol R:   0.00")

        self.detail_box.configure(state="normal")
        self.detail_box.delete("1.0", "end")
        self.detail_box.insert("1.0", "\n".join(lines))
        self._apply_detail_box_vol_lines()
        self.detail_box.configure(state="disabled")

    def on_vol_change(self, val: float):
        safe_val = max(0.0, min(1.0, _to_float(val, 0.7)))
        with self._lock:
            self.master_vol = safe_val
        self.lbl_vol.configure(text=f"Vol: {int(round(safe_val * 100))}%")

    def on_vol_release(self, _event=None):
        self._persist_current_settings()

    def on_pan_change(self, val: float):
        safe_pan = max(-1.0, min(1.0, _to_float(val, 0.0)))
        if abs(safe_pan) < 0.02:
            safe_pan = 0.0
            self.slider_pan.set(0.0)
        with self._lock:
            self.pan = safe_pan
        self.lbl_pan.configure(text=_format_pan_label(safe_pan))

    def on_pan_release(self, _event=None):
        self._persist_current_settings()

    def on_pan_reset(self, _event=None):
        self.slider_pan.set(0.0)
        self.on_pan_change(0.0)
        self._persist_current_settings()

    def select_track_only(self, idx: int):
        if not self.session or not (0 <= idx < len(self.session.tracks)):
            return
        with self._lock:
            playing = self.is_playing
            cur_t_idx = _to_int(self.current_track_idx, 0)
            if not playing:
                self.current_track_idx = idx
                self.track_elapsed = 0.0
                self._seek_requested = True
                self._gapless_transition = False
        self._highlight_track(idx, scroll_into_view=False)
        self._update_details(idx)
        if not playing or idx == cur_t_idx:
            self._set_seek_ui(0.0)
            self._refresh_session_progress_from_state()

    def select_and_play_track(self, idx: int):
        if not self.session or not (0 <= idx < len(self.session.tracks)):
            return
        with self._lock:
            self.current_track_idx = idx
            self.track_elapsed = 0.0
            self._seek_requested = True
            self._gapless_transition = False
        self._highlight_track(idx, scroll_into_view=True)
        self._update_details(idx)
        self._set_seek_ui(0.0)
        self._refresh_session_progress_from_state()
        self.on_start_click()

        # set detail_box Vol L/R to 0.00 on playback start
        if hasattr(self, '_sync_detail_box_lr_vol'):
            self._sync_detail_box_lr_vol(0.0, 0.0)

    def on_start_click(self):
        if not self.session or not self.session.tracks:
            return
        with self._lock:
            if not (0 <= self.current_track_idx < len(self.session.tracks)):
                self.current_track_idx = 0
            start_idx = self.current_track_idx
            self.is_playing = True
            self._seek_requested = True
            self._gapless_transition = False
            self._stop_event.clear()
            need_thread = self._play_thread is None or not self._play_thread.is_alive()

        self._persist_current_settings(min_interval_sec=1.0)
        self._highlight_track(start_idx, scroll_into_view=True)
        self._update_details(start_idx)
        self._refresh_session_progress_from_state()
        self.lbl_status.configure(text=self._t("status_playback_started"))
        if need_thread:
            self._play_thread = threading.Thread(target=self._playback_loop, daemon=True)
            self._play_thread.start()

        # set detail_box Vol L/R to 0.00 on playback start
        if hasattr(self, '_sync_detail_box_lr_vol'):
            self._sync_detail_box_lr_vol(0.0, 0.0)

    def on_pause_click(self):
        with self._lock:
            self.is_playing = False
            self._reset_detail_vol_cache()
            self._latest_meter_levels = (0.0, 0.0)
        self._persist_current_settings()
        self.vu_meter.reset()
        self._refresh_session_progress_from_state()
        self.lbl_status.configure(text=self._t("status_paused"))

    def _sync_track_editor_on_stop(self) -> None:
        idx = max(0, _to_int(getattr(self, "current_track_idx", 0), 0))
        if self.session and getattr(self.session, "tracks", None):
            idx = min(idx, len(self.session.tracks) - 1)
        self.last_track_idx = idx
        dlg = getattr(self, "_session_creator_dialog", None)
        if dlg is not None and hasattr(dlg, "winfo_exists") and dlg.winfo_exists():
            if hasattr(dlg, "sync_selected_track_index"):
                dlg.sync_selected_track_index(idx)

    def on_stop_click(self, reset_track: bool = False):
        with self._lock:
            self.is_playing = False
            self._reset_detail_vol_cache()
            self.track_elapsed = 0.0
            self._seek_requested = True
            self._gapless_transition = False
            if reset_track:
                self.current_track_idx = 0
            target_idx = (
                self.current_track_idx
                if (self.session and 0 <= self.current_track_idx < len(self.session.tracks))
                else 0
            )
            self._latest_meter_levels = (0.0, 0.0)
        self._stop_event.set()
        if self._play_thread and self._play_thread.is_alive() and threading.current_thread() is not self._play_thread:
            self._play_thread.join(timeout=0.5)
        self._set_seek_ui(0.0)
        self._refresh_session_progress_from_state()
        self.vu_meter.reset()
        if self.track_buttons:
            self._highlight_track(target_idx, scroll_into_view=bool(reset_track))
            self._update_details(target_idx)
        if reset_track:
            self._persist_current_settings()
        self.lbl_status.configure(text=self._t("status_stopped"))

        # set detail_box Vol L/R to 0.00 on stop
        if hasattr(self, '_sync_detail_box_lr_vol'):
            self._sync_detail_box_lr_vol(0.0, 0.0)
        self._sync_track_editor_on_stop()

    def _playback_loop(self):
        sr = int(max(8000, _to_int(self.sample_rate, DEFAULT_SAMPLE_RATE)))
        bs = int(max(64, _to_int(BLOCKSIZE, 2048)))
        fade_samples = max(8, min(bs, int(round(0.012 * sr))))

        last_ui_track = -1
        active_clip: Optional[AudioFileClip] = None
        last_ui_update = 0.0
        dbg_t_idx = -1
        dbg_vol = 0.0
        was_paused = False
        pending_fade_in = True

        def _close_clip():
            nonlocal active_clip
            if active_clip is not None:
                active_clip.close()
                active_clip = None

        def _apply_fade_in(stereo_blk: np.ndarray) -> np.ndarray:
            n = len(stereo_blk)
            if n == 0:
                return stereo_blk
            k = min(fade_samples, n)
            out = np.array(stereo_blk, dtype=np.float32, copy=True)
            ramp = np.linspace(0.0, 1.0, num=k, dtype=np.float32)[:, None]
            out[:k] *= ramp
            return out

        try:
            with sd.OutputStream(
                samplerate=sr,
                channels=2,
                dtype="float32",
                blocksize=bs,
            ) as stream:
                silent_blk = np.zeros((bs, 2), dtype=np.float32)
                for _ in range(3):
                    stream.write(silent_blk)

                with self._lock:
                    self.synth.reset_for_track(2)

                while not self._stop_event.is_set():
                    with self._lock:
                        playing = bool(self.is_playing)
                        session = self.session
                        t_idx = _to_int(self.current_track_idx, 0)
                        vol = float(max(0.0, min(1.0, _to_float(self.master_vol, 0.7))))
                        pan = float(max(-1.0, min(1.0, _to_float(self.pan, 0.0))))
                        loop_mode = self.loop_mode
                        seek_now = bool(self._seek_requested)
                        gapless_now = bool(self._gapless_transition)
                        cur_elapsed = float(max(0.0, _to_float(self.track_elapsed, 0.0)))
                        lang_now = self.language

                    dbg_t_idx = t_idx
                    dbg_vol = vol

                    if not playing or not session:
                        was_paused = True
                        stream.write(silent_blk)
                        with self._lock:
                            self._latest_meter_levels = (0.0, 0.0)
                        continue

                    if was_paused:
                        was_paused = False
                        pending_fade_in = True

                    if t_idx >= len(session.tracks):
                        _close_clip()
                        if loop_mode == "session" and len(session.tracks) > 0:
                            with self._lock:
                                self.current_track_idx = 0
                                self.track_elapsed = 0.0
                                self._seek_requested = True
                                self._gapless_transition = True
                            last_ui_track = -1
                            continue
                        with self._lock:
                            self.is_playing = False
                            self._reset_detail_vol_cache()
                            self.current_track_idx = 0
                            self.track_elapsed = 0.0
                            self._seek_requested = False
                            self._gapless_transition = False
                            self._latest_meter_levels = (0.0, 0.0)
                        total_sess_dur = self._session_total_duration(session)
                        self.after(
                            0,
                            lambda sd_tot=total_sess_dur: (
                                self._set_seek_ui(0.0),
                                self._set_session_progress_ui(sd_tot, sd_tot),
                                self.vu_meter.reset(),
                                self.lbl_status.configure(text=self._t("status_session_finished")),
                            ),
                        )

                    sess_meter_scale = _to_float(
                        getattr(session, "meter_scale", DEFAULT_AUDIO_METER_SCALE), DEFAULT_AUDIO_METER_SCALE
                    )
                    with self._lock:
                        self.synth.set_meter_scale(sess_meter_scale)
                        lang_now = self.language

                    track = session.tracks[t_idx]
                    effective_dur = float(max(0.05, _to_float(track.duration, 0.05)))
                    track_dur = effective_dur
                    track_changed = t_idx != last_ui_track
                    if track_changed:
                        _close_clip()
                        last_ui_track = t_idx
                        if not gapless_now:
                            pending_fade_in = True
                        if track.audio_path:
                            active_clip = AudioFileClip(track.audio_path, target_sample_rate=sr, lang=lang_now)
                            effective_dur = float(max(0.05, _to_float(active_clip.duration, 0.05)))
                            track_dur = effective_dur
                            active_clip.seek_to(cur_elapsed)
                        elif gapless_now:
                            with self._lock:
                                self.synth.continue_for_track(max(2, len(track.subtracks)), carry_sec=cur_elapsed)
                        else:
                            with self._lock:
                                self.synth.seek_to(cur_elapsed, track)
                        with self._lock:
                            self._seek_requested = False
                            self._gapless_transition = False
                    elif seek_now:
                        pending_fade_in = True
                        if active_clip is not None:
                            active_clip.seek_to(cur_elapsed)
                        else:
                            with self._lock:
                                self.synth.seek_to(cur_elapsed, track)
                        with self._lock:
                            self._seek_requested = False
                            self._gapless_transition = False

                    if active_clip is not None:
                        if loop_mode == "track":
                            read_frames = bs
                        else:
                            rem_frames = max(0, int(round((track_dur - cur_elapsed) * sr)))
                            read_frames = min(bs, max(1, rem_frames))
                        scaled_audio, raw_audio = active_clip.read_block(read_frames, vol, loop_track=(loop_mode == "track"))
                        stereo_scaled = _apply_pan_stereo(_to_float32_stereo(scaled_audio, read_frames), pan)
                        stereo_raw = _apply_pan_stereo(_to_float32_stereo(raw_audio, read_frames), pan)
                        if pending_fade_in:
                            stereo_scaled = _apply_fade_in(stereo_scaled)
                            stereo_raw = _apply_fade_in(stereo_raw)
                            pending_fade_in = False
                        stream.write(stereo_scaled)

                        meter_scale = active_clip.meter_scale
                        left_lvl = float(np.max(np.abs(stereo_raw[:, 0]))) * meter_scale
                        right_lvl = float(np.max(np.abs(stereo_raw[:, 1]))) * meter_scale
                        wrapped_now = bool(getattr(active_clip, "_last_loop_wrapped", False))
                        finished_now = (not wrapped_now) and (active_clip.cursor >= active_clip.total_frames)

                        track_finished = False
                        next_elapsed = cur_elapsed + (len(stereo_scaled) / sr)
                        overflow_sec = max(0.0, next_elapsed - track_dur)
                        with self._lock:
                            if self._seek_requested:
                                continue
                            self._latest_meter_levels = (left_lvl, right_lvl)
                            # sync Vol L/R with VU-meter for active FLAC clip
                            if getattr(active_clip, 'is_flac', False):
                                l_flac_pct = max(0.0, min(100.0, left_lvl * 100.0))
                                r_flac_pct = max(0.0, min(100.0, right_lvl * 100.0))
                                self._latest_lr_vol_pct = (l_flac_pct, r_flac_pct)
                            if finished_now or (next_elapsed >= track_dur and not (loop_mode == "track" and wrapped_now)):
                                track_finished = True
                                if loop_mode == "track":
                                    self.track_elapsed = 0.0
                                    self._gapless_transition = True
                                else:
                                    self.current_track_idx += 1
                                    self.track_elapsed = overflow_sec
                                    self._gapless_transition = True
                                elapsed = track_dur
                            else:
                                self.track_elapsed = next_elapsed
                                elapsed = next_elapsed

                        if track_finished:
                            if loop_mode == "track":
                                if not getattr(active_clip, "_last_loop_wrapped", False):
                                    active_clip.seek_to(0.0)
                                active_clip._last_loop_wrapped = False
                                elapsed = 0.0
                            else:
                                _close_clip()
                    else:
                        rem_sec = max(0.0, track_dur - cur_elapsed)
                        rem_frames = max(1, int(np.ceil(rem_sec * sr)))
                        render_frames = min(bs, rem_frames)
                        with self._lock:
                            scaled_audio, raw_audio = self.synth.render_block(track, render_frames, vol)
                            meter_scale = self.synth.meter_scale
                        stereo_scaled = _apply_pan_stereo(_to_float32_stereo(scaled_audio, render_frames), pan)
                        stereo_raw = _apply_pan_stereo(_to_float32_stereo(raw_audio, render_frames), pan)
                        if pending_fade_in:
                            stereo_scaled = _apply_fade_in(stereo_scaled)
                            stereo_raw = _apply_fade_in(stereo_raw)
                            pending_fade_in = False
                        stream.write(stereo_scaled)
                        left_lvl = float(np.max(np.abs(stereo_raw[:, 0]))) * meter_scale
                        right_lvl = float(np.max(np.abs(stereo_raw[:, 1]))) * meter_scale
                        st_l = track.subtracks[0] if len(track.subtracks) > 0 else None
                        st_r = track.subtracks[1] if len(track.subtracks) > 1 else None
                        l_vol_pct = _compute_channel_vol_pct(st_l, cur_elapsed)
                        r_vol_pct = _compute_channel_vol_pct(st_r, cur_elapsed)

                        track_finished = False
                        next_elapsed = cur_elapsed + (render_frames / sr)
                        overflow_sec = max(0.0, next_elapsed - track_dur)
                        with self._lock:
                            if self._seek_requested:
                                continue
                            self._latest_meter_levels = (left_lvl, right_lvl)
                            self._latest_lr_vol_pct = (l_vol_pct, r_vol_pct)
                            if next_elapsed >= track_dur:
                                track_finished = True
                                if loop_mode == "track":
                                    self.track_elapsed = 0.0
                                    self._gapless_transition = True
                                else:
                                    self.current_track_idx += 1
                                    self.track_elapsed = overflow_sec
                                    self._gapless_transition = True
                                elapsed = track_dur
                            else:
                                self.track_elapsed = next_elapsed
                                elapsed = next_elapsed

                        if track_finished and loop_mode == "track":
                            with self._lock:
                                self.synth.continue_for_track(max(2, len(track.subtracks)), carry_sec=0.0)
                            elapsed = 0.0

                    if track_changed:
                        sess_total_on_switch = self._session_total_duration(session)
                        sess_elapsed_on_switch = self._session_elapsed_sec(session, t_idx, cur_elapsed)
                        is_tr_mode = loop_mode == "track"
                        self.after(
                            0,
                            lambda i=t_idx, se=sess_elapsed_on_switch, st=sess_total_on_switch, tm=is_tr_mode, te=cur_elapsed, td=track_dur: (
                                self._highlight_track(i, scroll_into_view=True),
                                self._update_details(i),
                                self._set_session_progress_ui(
                                    se, st, track_mode=tm, track_elapsed_sec=te, track_dur_sec=td
                                ),
                            ),
                        )

                    now = time.monotonic()
                    if now - last_ui_update >= 0.15 or track_finished:
                        last_ui_update = now
                        ratio = min(1.0, elapsed / max(0.05, track_dur))
                        sess_total_sec = self._session_total_duration(session)
                        sess_elapsed_sec = self._session_elapsed_sec(session, t_idx, elapsed)
                        is_tr_mode = loop_mode == "track"
                        loop_suffix = (
                            self._t("status_loop_suffix", mode=self._loop_key_to_display(loop_mode))
                            if loop_mode != "off"
                            else ""
                        )
                        status_txt = self._t(
                            "status_playing_track",
                            idx=t_idx,
                            name=track.name,
                            cur=min(elapsed, track_dur),
                            dur=track_dur,
                            loop=loop_suffix,
                        )
                        self.after(
                            0,
                            lambda pr=ratio, se=sess_elapsed_sec, st=sess_total_sec, tm=is_tr_mode, te=min(elapsed, track_dur), td=track_dur, s=status_txt: (
                                self._set_seek_ui(pr),
                                self._set_session_progress_ui(
                                    se, st, track_mode=tm, track_elapsed_sec=te, track_dur_sec=td
                                ),
                                self.lbl_status.configure(text=s),
                            ),
                        )

        except Exception as exc:
            with self._lock:
                self.is_playing = False
                self._reset_detail_vol_cache()
                self._latest_meter_levels = (0.0, 0.0)
            diag = self._t(
                "status_audio_error",
                idx=dbg_t_idx,
                error=exc,
                sr=type(sr).__name__,
                bs=type(bs).__name__,
                vol=type(dbg_vol).__name__,
            )
            self.after(
                0,
                lambda msg=diag: (self.vu_meter.reset(), self.lbl_status.configure(text=msg)),
            )
        finally:
            _close_clip()


def _install_ctk_scrollable_str_widget_guard():
    cls = getattr(ctk, "CTkScrollableFrame", None)
    orig = getattr(cls, "_check_if_valid_scroll", None)
    if cls is None or not callable(orig):
        return
    if getattr(cls, "_codex_str_widget_guard", False):
        return

    def _guarded_check_if_valid_scroll(self, widget):
        if isinstance(widget, str):
            try:
                widget = self.nametowidget(widget)
            except Exception:
                return False
        if widget is None or not hasattr(widget, "master"):
            return False
        try:
            return orig(self, widget)
        except AttributeError:
            return False

    cls._check_if_valid_scroll = _guarded_check_if_valid_scroll
    cls._codex_str_widget_guard = True

_install_ctk_scrollable_str_widget_guard()

if __name__ == "__main__":
    default_path = ""
    app = EStimPlayerApp(
        initial_file=default_path if os.path.exists(default_path) else None,
        sample_rate=DEFAULT_SAMPLE_RATE,
    )
    app.mainloop()
