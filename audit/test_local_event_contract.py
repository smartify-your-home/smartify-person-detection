"""Test the offline evaluation against synthetic frames and the real app functions."""
import contextlib
import io
from pathlib import Path
import tempfile
import unittest
import cv2
import numpy as np
from compare_local_events import event_detector, load_app_function, match

class FakeModel:
    def __init__(self, confidence):
        self.confidence=confidence
        self.calls=[]
    def detect_persons(self, frame, threshold, nms):
        self.calls.append((frame.shape,threshold,nms))
        h,w=frame.shape[:2]
        return [(0,0,w,h,self.confidence)] if self.confidence>=threshold else []

class EventContract(unittest.TestCase):
    def test_exact_analyze_color_and_low_confidence_exception(self):
        with tempfile.TemporaryDirectory() as temp:
            path=Path(temp)/"synthetic.png"
            for color,conf,expected in [((0,255,255),.3,(True,True)),((255,0,0),.3,(False,False)),((255,0,0),.9,(False,True)),((0,255,255),.1,(False,False))]:
                self.assertTrue(cv2.imwrite(str(path),np.full((100,200,3),color,dtype=np.uint8)))
                model=FakeModel(conf)
                fn=event_detector(model,.45,.18,[.5,.5,.5,.5],.5)
                with contextlib.redirect_stdout(io.StringIO()):
                    result=fn(path)
                self.assertEqual(result[:2],expected)
                self.assertEqual(model.calls,[((50,100,3),.25,.5)])
    def test_one_to_one_matching_penalizes_duplicates(self):
        self.assertEqual(match([(0,0,10,10,.9),(0,0,10,10,.8)],[[0,0,10,10]]),(1,1,0))
    def test_actual_detector_extracts_without_starting_app(self):
        fn=load_app_function("detect_persons",{"cv2":cv2,"np":np})
        self.assertEqual(fn(np.zeros((0,1,3),np.uint8),.45),[])

if __name__=="__main__":
    unittest.main()
