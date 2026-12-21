import unittest,sys,tempfile
from pathlib import Path
from unittest.mock import patch,MagicMock
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import retrieve as r
BASE='/apps/示例'
FILE=BASE+'/笔记.txt'
def record(path=FILE,folder=False):
    return dict(path=path,size=3,fs_id=123,isdir=int(folder))
class TestRead(unittest.TestCase):
    def test_recursive(self):
        with patch.object(r.oauth,'api',side_effect=[{'list':[record(BASE+'/课程',True)]},{'list':[record(BASE+'/课程/笔记.txt')]}]):
            self.assertEqual(r.browse(BASE,BASE,'fake','笔记',20)['items'][0]['path'],'课程/笔记.txt')
    def test_scope(self):
        with patch.object(r.oauth,'api',return_value={'list':[record('/apps/其他/笔记.txt')]}), self.assertRaises(r.Stop):
            list(r.children(BASE,'fake'))
    def transfer(self,output=None,content=b'abc',url='https://d.pcs.baidu.com/test',path=FILE):
        stub=MagicMock()
        f=stub.open.return_value.__enter__.return_value
        f.status=200;f.read.side_effect=[content,b'']
        with patch.object(r.oauth,'api',side_effect=[{'list':[record()]},{'list':[dict(record(path),dlink=url)]}]),patch.object(r,'build_opener',return_value=stub):
            return r.fetch(FILE,'fake',output)
    def test_text(self):self.assertEqual(self.transfer()['untrusted_text'],'abc')
    def test_invalid(self):
        for opts in [dict(content=b'xx'),dict(content=b'\x00ab'),dict(path='/apps/other/x'),dict(url='https://d.pcs.baidu.com.example.org/')]:
            with self.assertRaises(r.Stop):self.transfer(**opts)
    def test_no_overwrite(self):
        with tempfile.TemporaryDirectory() as directory:
            p=Path(directory)/'local'
            with self.assertRaises(r.Stop):self.transfer(p,b'a')
            self.assertFalse(list(Path(directory).iterdir()))
            self.transfer(p)
            with self.assertRaises(r.Stop):self.transfer(p,b'xxx')
            self.assertEqual(p.read_bytes(),b'abc')
    def test_redirect(self):
        with self.assertRaises(r.Stop):r.FileRedirect().redirect_request(None,None,302,'',{},'https://example.org/')
if __name__=='__main__':unittest.main()
