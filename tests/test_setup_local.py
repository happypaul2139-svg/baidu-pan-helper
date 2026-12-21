import sys
import time
import unittest
from pathlib import Path
from unittest.mock import patch, call, ANY

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
import oauth
import setup_local as setup


class Setup(unittest.TestCase):
    def setUp(self):
        vault = patch('oauth.vault')
        self.backend = vault.start().return_value
        self.addCleanup(vault.stop)
        session = patch('oauth.session')
        self.session = session.start()
        self.addCleanup(session.stop)
        self.session.return_value = dict(renewable=True, expires=time.time()+100)

    def test_existing(self):
        setup.connect()
        self.session.assert_called_once_with('status')

    def test_first(self):
        self.backend.get_password.return_value = None
        setup.connect()
        self.assertEqual(self.session.call_args_list, [call('login',validate=ANY),call('status')])

    def test_replace(self):
        setup.connect(True)
        self.backend.get_password.assert_not_called()
        self.session.assert_any_call('login',validate=ANY)

    def test_cancel(self):
        self.session.side_effect = oauth.Stop('取消')
        with self.assertRaises(oauth.Stop):
            setup.connect(True)
        self.assertEqual(self.session.call_count, 1)

    def test_prepare_only(self):
        with patch.object(setup,'prepare'), patch.object(sys,'argv',['setup_local.py','prepare']):
            setup.main()
        self.session.assert_not_called()
