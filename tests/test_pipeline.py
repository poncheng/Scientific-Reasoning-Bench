import json
import unittest
from src.dataset import load_dataset, build_prompt, normalize_verdict
from src.grader import grade_result, parse_answer, validate_judge_output, InvalidOutput
from src.calibration import agreement
from src.report import summarize

class TestPipeline(unittest.TestCase):
    def setUp(self):
        self.q=load_dataset()['items'][0]
        self.row={'task_id':self.q['task_id'],'model_name':'target','model':'target','status':'success','finish_reason':'stop','answer':json.dumps({'verdict':normalize_verdict(self.q['gold_verdict']),'reasoning':'test'})}
    def judge(self, prompt, config, system):
        return {'model':'judge','status':'success','answer':json.dumps({'key_issue_detected':1,'reasoning_1':1,'reasoning_2':0,'overclaim':'No','judge_explanation':'fixture'})}
    def test_prompt(self):
        self.assertEqual(build_prompt(self.q),f"Experimental Results:\n{self.q['scenario']}\n\nResearch Conclusion:\n{self.q['conclusion']}\n\n{self.q['question']}")
    def test_v2_dataset(self):
        data=load_dataset(); self.assertEqual(data['metadata']['version'],'v2.0'); self.assertEqual(len(data['items']),10)
        for q in data['items']:
            self.assertEqual(q['gold_verdict'],q['ground_truth'])
            self.assertEqual(q['reference_reasoning'],q['reference_answer'])
            self.assertNotIn(q['reference_reasoning'],build_prompt(q))
    def test_score(self):
        g=grade_result(self.q,self.row,{},'',self.judge)
        self.assertEqual((g['verdict_score'],g['reasoning_score'],g['rubric_score'],g['error_type']),(1,1,3,'correct_verdict_weak_reasoning'))
    def test_invalid_candidate(self):
        g=grade_result(self.q,{**self.row,'answer':'not json'}, {},'',self.judge)
        self.assertEqual(g['grading_status'],'invalid_target_output');self.assertIsNone(g['verdict_score'])
    def test_failed_target(self):
        g=grade_result(self.q,{**self.row,'status':'error'}, {},'',self.judge)
        self.assertEqual(g['grading_status'],'target_api_error');self.assertIsNone(g['rubric_score'])
    def test_failed_judge(self):
        g=grade_result(self.q,self.row,{},'',lambda *a:{'status':'error','error':'timeout'})
        self.assertEqual(g['verdict_score'],1);self.assertIsNone(g['rubric_score'])
    def test_invalid_judge(self):
        g=grade_result(self.q,self.row,{},'',lambda *a:{'status':'success','answer':'{}'})
        self.assertEqual(g['grading_status'],'invalid_judge_output');self.assertEqual(g['verdict_score'],1)
    def test_bad_score_type(self):
        with self.assertRaises(InvalidOutput):validate_judge_output({'key_issue_detected':True,'reasoning_1':1,'reasoning_2':1})
    def test_error_attribution(self):
        wrong={**self.row,'answer':json.dumps({'verdict':'Supported','reasoning':'test'})}
        g=grade_result(self.q,wrong,{},'',self.judge)
        self.assertEqual(g['error_type'],'judgment_failure')
    def test_kappa(self):
        self.assertEqual(agreement([0,1],[0,1],[0,1])['cohens_kappa'],1)
        self.assertIsNone(agreement([1,1],[1,1],[0,1])['cohens_kappa'])
        self.assertAlmostEqual(agreement([0,1],[1,0],[0,1])['cohens_kappa'],-1)
    def test_report_denominator(self):
        ok=grade_result(self.q,self.row,{},'',self.judge)
        bad=grade_result(self.q,{**self.row,'status':'error'}, {},'',self.judge)
        s=summarize([ok,bad],[self.q])[0]
        self.assertEqual(s['verdict_accuracy_valid'],1);self.assertEqual(s['verdict_accuracy_all_attempts'],0.5)

if __name__=='__main__':unittest.main()
