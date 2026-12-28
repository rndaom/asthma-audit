from copy import deepcopy
import unittest

from export import check

RECORD=dict(attempts=['HTTP_200'],sha256='a'*64, pmcid='PMC101',version=1,
            status='parsed', tables=1, pairs=[],
            checks=dict(aggregate_counts=0,intervals=1,regression=0,scales=0),
            flags=[dict(table=1,row=2,col=3,rule='ci_outside',method='intervals',
                        numbers=[0.33,0.52,0.98])])

class Export(unittest.TestCase):
    def test_failure_is_not_zero(self):
        row=deepcopy(RECORD)
        del row['checks']['scales']
        with self.assertRaises(ValueError):
            check(row)
        row['errors']={'scales':'ValueError'}
        check(row)

    def test_suspect_pair(self):
        row=deepcopy(RECORD)
        row['pairs']=[[1,3,2,'across','0.843','0.11','0.3989488658',1]]
        check(row)
        row['pairs'][0][-1]=0
        with self.assertRaises(ValueError):
            check(row)

    def test_flag_requires_method(self):
        row=deepcopy(RECORD)
        row['checks']['intervals']=0
        with self.assertRaises(ValueError):
            check(row)

    def test_access_limit(self):
        row=dict(pmcid='PMC200',version=1,attempts=['HTTP_404'],status='HTTP_404')
        check(row)
        row['status']='parsed'
        with self.assertRaises(ValueError):
            check(row)
