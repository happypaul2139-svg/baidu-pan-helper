import json
import sys
import time
import unittest
from pathlib import Path
from unittest.mock import patch, MagicMock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
import oauth
import save


class Auth(unittest.TestCase):
    def setUp(self):
        self.data = {}
        backend = MagicMock()
        backend.get_password.side_effect = lambda s,k: self.data.get(k)
        backend.set_password.side_effect = lambda s,k,v: self.data.update({k:v})
        backend.delete_password.side_effect = lambda s,k: self.data.pop(k)
        for name, value in [('vault', MagicMock(return_value=backend)), ('build_opener', MagicMock())]:
            mock = patch.object(oauth, name, value)
            mock.start()
            self.addCleanup(mock.stop)
        self.opener = oauth.build_opener.return_value.open
        self.response = self.opener.return_value.__enter__.return_value.read
        self.old = dict(app='测试', token='old', expires=0, ak='client', sk='private', refresh='single')
        self.data['active'] = json.dumps(self.old)
        self.reply = dict(access_token='new', expires_in=3600, refresh_token='next', authorized_paths=['/apps/测试'])
        self.response.return_value = json.dumps(self.reply).encode()

    def test_rotate_and_reuse(self):
        for _ in range(2):
            info = oauth.session('get')
            self.assertEqual(info['token'], 'new')
            self.assertFalse({'refresh','ak','sk'} & info.keys())
        self.opener.assert_called_once()
        req = self.opener.call_args[0][0]
        self.assertEqual(req.full_url, 'https://pan.baidu.com/xpan/oauth/refreshtoken')
        self.assertEqual(json.loads(req.data)['refresh_token'], 'single')
        self.assertEqual(json.loads(self.data['active'])['refresh'], 'next')

    def test_lost_response(self):
        self.response.side_effect = TimeoutError('private')
        for _ in range(2):
            with self.assertRaises(oauth.Stop) as err:
                oauth.session('get')
            self.assertNotIn('private', str(err.exception))
        self.opener.assert_called_once()

    def test_legacy(self):
        self.data['active'] = json.dumps(dict(app='测试',token='old',expires=time.time()+100))
        self.assertFalse(oauth.session('get')['renewable'])
        self.opener.assert_not_called()

    def test_local_status_logout(self):
        self.assertTrue(oauth.session('status')['renewable'])
        oauth.session('logout')
        self.assertFalse(self.data)
        self.opener.assert_not_called()

    def test_directory(self):
        with self.assertRaises(oauth.Stop):
            oauth.exchange('code2token','ak','sk','其他',code='code')

    def test_cancel(self):
        with patch('prompt.credentials',side_effect=oauth.Stop('取消')),self.assertRaises(oauth.Stop):
            oauth.session('login',validate=save.component)
        self.assertEqual(json.loads(self.data['active']),self.old)

    def test_gui_login(self):
        with patch('prompt.credentials',return_value=['测试','client','private']),patch.object(oauth,'authorize',return_value=self.old):
            oauth.session('login',validate=save.component)
        self.assertEqual(json.loads(self.data['active']),self.old)
