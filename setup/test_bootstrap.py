"""Offline restore tests: repeat runs, integrity, bounded advice and archive containment."""
import importlib.util
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import zipfile

spec = importlib.util.spec_from_file_location('restore_bootstrap', Path(__file__).with_name('bootstrap.py'))
b = importlib.util.module_from_spec(spec)
spec.loader.exec_module(b)


class RestoreTests(unittest.TestCase):
    def test_legacy_voice_config_is_backed_up_and_migrated_without_touching_output(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)/'project'
            b.write(root/'setup/dependencies.json', {'project':'contentfactory'})
            old = {'speaker':'Aman', 'model_repository':'ai4bharat/indic-parler-tts', 'note':'preserve this'}
            template = {'speaker':'Aman', 'engine':'chatterbox-hindi-v1'}
            b.write(root/'HistoryForge/config/voice.json', old)
            b.write(root/'HistoryForge/config/voice.template.json', template)
            b.write(root/'HistoryForge/Output/saved-production.json', {'immutable':True})
            obj = b.Installer(root, Path(folder)/'shared', {'profile':'standard'}, 'unused')
            obj.migrate_voice_config()
            obj.migrate_voice_config()
            self.assertEqual(b.read(root/'.setup/retired-parler-voice-config.json'), old)
            self.assertEqual(b.read(root/'HistoryForge/config/voice.json'), template)
            self.assertEqual(b.read(root/'HistoryForge/Output/saved-production.json'), {'immutable':True})

    def test_second_checkout_reuses_registered_shared_install_with_any_folder_name(self):
        with tempfile.TemporaryDirectory() as folder:
            base = Path(folder)
            shared, first, second = base/'runtime', base/'history-copy', base/'news-copy'
            for root, project in ((first, 'contentfactory'), (second, 'news')):
                b.write(root/'setup/dependencies.json', {'project':project})
            paths = {'voice_python':str(shared/'envs/chatterbox/Scripts/python.exe'),
                     'chatterbox_model':str(shared/'models/ChatterboxHindi')}
            b.write(shared/'runtime-components.json', paths)
            for root in (first, second):
                obj = b.Installer(root, shared, {'profile':'standard'}, 'unused', check=True)
                for key, value in paths.items():
                    self.assertEqual(obj.candidates(key, root/'unused')[0], Path(value))

    def test_voice_support_is_shared_idempotent_and_never_overwrites_changed_reference(self):
        with tempfile.TemporaryDirectory() as folder:
            base = Path(folder)
            shared = base/'runtime'
            identity = {'reference':'Data/reference.wav'}
            for project in ('contentfactory', 'news'):
                root = base/project
                b.write(root/'setup/dependencies.json', {'project':project})
                (root/'setup/assets').mkdir()
                (root/'setup/voice_engine.py').write_text('# engine\n')
                reference = root/'setup/assets/aman-reference.wav'
                reference.write_bytes(b'approved reference')
                identity['reference_sha256'] = b.sha(reference)
                if project == 'news':
                    # Seeded News content must not override the first clone's shared reference.
                    (root/'Data').mkdir()
                    (root/'Data/reference.wav').write_bytes(b'approved reference')
                obj = b.Installer(root, shared, {'profile':'standard'}, 'unused')
                obj.voice_support(identity)
                if project == 'contentfactory':
                    first = obj.config.copy()
                    b.write(shared/'runtime-components.json', first)
                    stamps = {k:Path(first[k]).stat().st_mtime_ns for k in ('voice_reference','voice_backend')}
                else:
                    for key, stamp in stamps.items():
                        self.assertEqual(obj.config[key], first[key])
                        self.assertEqual(Path(obj.config[key]).stat().st_mtime_ns, stamp)
            target = Path(obj.config['voice_reference'])
            target.write_bytes(b'changed')
            (root/'Data/reference.wav').unlink()
            with self.assertRaisesRegex(RuntimeError, 'refusing to overwrite'):
                obj.voice_support(identity)
            self.assertEqual(target.read_bytes(), b'changed')

    def test_verified_download_is_a_network_free_noop(self):
        with tempfile.TemporaryDirectory() as folder:
            file = Path(folder) / 'model.bin'
            file.write_bytes(b'known bytes')
            before = file.stat().st_mtime_ns
            with patch.object(b.HTTP, 'open', side_effect=AssertionError('Network must not be used')):
                self.assertFalse(b.fetch('https://example.invalid/model', file, b.sha(file), file.stat().st_size))
            self.assertEqual(before, file.stat().st_mtime_ns)

    def test_mismatch_never_replaces_existing_dependency(self):
        with tempfile.TemporaryDirectory() as folder:
            file = Path(folder) / 'model.bin'
            file.write_bytes(b'original')
            with self.assertRaisesRegex(RuntimeError, 'differs'):
                b.fetch('https://example.invalid', file, '0' * 64)
            self.assertEqual(file.read_bytes(), b'original')

    def test_bad_download_is_not_activated(self):
        with tempfile.TemporaryDirectory() as folder:
            file = Path(folder) / 'model.bin'
            with patch.object(b.HTTP, 'open', return_value=io.BytesIO(b'wrong')):
                with self.assertRaisesRegex(RuntimeError, 'checksum'):
                    b.fetch('https://example.invalid', file, '0' * 64, 5)
            self.assertFalse(file.exists())

    def test_archive_escape_is_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            archive = Path(folder) / 'unsafe.zip'
            with zipfile.ZipFile(archive, 'w') as stream:
                stream.writestr('../escaped.txt', b'no')
            with self.assertRaises(ValueError):
                b.extract_zip(archive, Path(folder) / 'target')
            self.assertFalse((Path(folder) / 'escaped.txt').exists())

    def test_fallback_still_requires_pinned_bytes(self):
        with tempfile.TemporaryDirectory() as folder:
            file = Path(folder) / 'model.bin'
            with patch.object(b.HTTP, 'open', side_effect=[OSError('transient'), io.BytesIO(b'wrong')]), patch.object(b.time, 'sleep'):
                with self.assertRaisesRegex(RuntimeError, 'checksum'):
                    b.fetch('https://example.invalid/pinned', file, '0' * 64, 5, ['https://example.invalid/main'])
            self.assertFalse(file.exists())

    def test_fallback_cannot_change_official_host(self):
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaisesRegex(ValueError, 'same official host'):
                b.fetch('https://example.invalid/pinned', Path(folder) / 'model', '0' * 64,
                        fallbacks=['https://untrusted.invalid/model'])

    def test_archive_link_is_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            archive = Path(folder) / 'unsafe.zip'
            with zipfile.ZipFile(archive, 'w') as stream:
                item = zipfile.ZipInfo('link')
                item.create_system = 3
                item.external_attr = 0o120777 << 16
                stream.writestr(item, 'outside')
            with self.assertRaisesRegex(ValueError, 'symbolic'):
                b.extract_zip(archive, Path(folder) / 'target')

    def test_source_commit_must_match_not_only_version(self):
        wanted = [{'name': 'voice', 'version': '1.0', 'commit': 'abc123', 'line': 'voice @ source'}]
        inventory = {'voice': {'version': '1.0', 'direct': {'vcs_info': {'commit_id': 'other'}}}}
        self.assertEqual(len(b.missing_packages(inventory, wanted)), 1)
        inventory['voice']['direct']['vcs_info']['commit_id'] = 'abc123'
        self.assertEqual(b.missing_packages(inventory, wanted), [])

    def test_advisor_is_cached_and_has_a_hard_output_budget(self):
        hardware = {'ram_gib': 32, 'cores': 16, 'gpus': [{'vram_mib': 24000}]}
        calls = []
        def api(route, body=None):
            calls.append((route, body))
            if route == '/api/tags': return {'models': [{'name': 'qwen3:8b'}]}
            self.assertEqual(body['options']['num_predict'], 64)
            self.assertFalse(body['think'])
            return {'response': '{"profile":"high"}', 'prompt_eval_count': 150, 'eval_count': 8}
        with tempfile.TemporaryDirectory() as folder:
            cache = Path(folder) / 'advisor.json'
            result = b.local_advice(hardware, ['standard', 'high'], cache, api)
            self.assertEqual(result['profile'], 'high')
            b.local_advice(hardware, ['standard', 'high'], cache, lambda *a: self.fail('Cached recommendation called AI'))
        self.assertEqual(len(calls), 2)

    def test_advisor_cannot_add_an_engine_or_command(self):
        hardware = {'ram_gib': 32, 'cores': 16, 'gpus': []}
        def api(route, body=None):
            return {'models': [{'name': 'qwen3:8b'}]} if body is None else {'response': '{"profile":"unapproved","command":"run me"}'}
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaises(ValueError):
                b.local_advice(hardware, ['standard'], Path(folder) / 'cache.json', api)

    def test_same_state_write_preserves_timestamp(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'state.json'
            b.write(path, {'ready': True})
            before = path.stat().st_mtime_ns
            b.write(path, {'ready': True})
            self.assertEqual(before, path.stat().st_mtime_ns)

    def test_seed_never_overwrites_saved_content(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            b.write(root / 'setup/seed-files.json', ['Data/reference.txt'])
            (root / 'assets/seed/Data').mkdir(parents=True)
            (root / 'assets/seed/Data/reference.txt').write_text('default')
            (root / 'Data').mkdir()
            (root / 'Data/reference.txt').write_text('existing user data')
            obj = object.__new__(b.Installer)
            obj.root, obj.setup, obj.check = root, root / 'setup', False
            obj.row = lambda *a, **kw: None
            obj.seed()
            self.assertEqual((root / 'Data/reference.txt').read_text(), 'existing user data')


if __name__ == '__main__': unittest.main()
