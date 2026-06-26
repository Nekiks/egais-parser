import unittest
import os
import tempfile
import shutil
from src.paths import get_main_path

class TestPaths(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        
    def tearDown(self):
        shutil.rmtree(self.temp_dir)
        
    def test_get_main_path_success(self):
        open(os.path.join(self.temp_dir, '.maindir'), 'w').close()
        
        sub_dir = os.path.join(self.temp_dir, 'sub1', 'sub2')
        os.makedirs(sub_dir)
        
        main_path = get_main_path(start_dir=sub_dir)
        self.assertEqual(os.path.abspath(main_path), os.path.abspath(self.temp_dir))
        
    def test_get_main_path_not_found(self):
        with self.assertRaises(FileNotFoundError):
            get_main_path(start_dir=self.temp_dir)

if __name__ == '__main__':
    unittest.main()
