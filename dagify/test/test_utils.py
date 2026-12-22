# Copyright 2024 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

import unittest
import xml.etree.ElementTree as ET

from ..converter.utils import clean_converter_type, parse_universal_format


class TestClass(unittest.TestCase):
    def test_controlm_sub_folder_preserves_jobs_and_dependencies(self):
        root = ET.fromstring("""
            <DEFTABLE>
                <SMART_FOLDER>
                    <JOB JOBNAME="start">
                        <OUTCOND NAME="ready" SIGN="+" />
                    </JOB>
                    <SUB_FOLDER>
                        <INCOND NAME="folder_condition" />
                        <JOB JOBNAME="first"><INCOND NAME="ready" /></JOB>
                        <SUB_FOLDER>
                            <JOB JOBNAME="second"><INCOND NAME="ready" /></JOB>
                        </SUB_FOLDER>
                    </SUB_FOLDER>
                </SMART_FOLDER>
            </DEFTABLE>
        """)
        uf = parse_universal_format(root, "controlm")
        tasks = uf.get_tasks()
        self.assertEqual([task.JOBNAME for task in tasks], ["start", "first", "second"])
        self.assertEqual(tasks[1].get_in_condition_count(), 1)
        for task in tasks:
            task.set_dag_name("example")
        uf.calculate_dag_dependencies_controlm()
        self.assertEqual(
            [dep["task_name"] for dep in tasks[0].get_dependent_tasks()],
            ["first", "second"],
        )

    def test_utils_func_clean_converter_type(self):
        self.assertEqual(clean_converter_type("1 2 3 4 5 6"), "123456")
        self.assertEqual(clean_converter_type("1_2-3!4*5() +6"), "123456")

    def test_utils_func_clean_converter_type_controlm_variants(self):
        self.assertEqual(clean_converter_type("control m"), "CONTROLM")
        self.assertEqual(clean_converter_type("control-m"), "CONTROLM")
        self.assertEqual(clean_converter_type("controlM"), "CONTROLM")
        self.assertEqual(clean_converter_type("ControlM"), "CONTROLM")
        self.assertEqual(clean_converter_type("Control-M"), "CONTROLM")
        self.assertEqual(clean_converter_type("Control_M"), "CONTROLM")
        self.assertEqual(clean_converter_type("Control M"), "CONTROLM")


if __name__ == '__main__':
    unittest.main()
