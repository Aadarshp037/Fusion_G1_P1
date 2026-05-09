import csv
import os
from django.test.runner import DiscoverRunner
from unittest.runner import TextTestResult, TextTestRunner

class ReportingTestResult(TextTestResult):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.recorded_tests = []

    def get_metadata(self, test, status_override=None, error_msg=""):
        test_id = getattr(test, '_test_id', test.id())
        source_id = getattr(test, '_uc_id', getattr(test, '_br_id', getattr(test, '_wf_id', 'UNKNOWN')))
        category = getattr(test, '_test_category', '')
        scenario = getattr(test, '_scenario', '')
        preconditions = getattr(test, '_preconditions', '')
        action = getattr(test, '_input_action', '')
        expected = getattr(test, '_expected_result', '')
        actual = getattr(test, '_actual_result', error_msg)
        status = getattr(test, '_status', status_override or 'Fail')
        evidence = getattr(test, '_evidence', '')
        
        return {
            'Test ID': test_id,
            'Source ID': source_id,
            'Category': category,
            'Scenario': scenario,
            'Preconditions': preconditions,
            'Input / Action': action,
            'Expected Result': expected,
            'Actual Result': actual,
            'Status': status,
            'Evidence': evidence,
            'Tester': 'Antigravity Automated Suite'
        }

    def addSuccess(self, test):
        super().addSuccess(test)
        self.recorded_tests.append(self.get_metadata(test, 'Pass'))

    def addFailure(self, test, err):
        super().addFailure(test, err)
        self.recorded_tests.append(self.get_metadata(test, 'Fail', str(err[1])))

    def addError(self, test, err):
        super().addError(test, err)
        self.recorded_tests.append(self.get_metadata(test, 'Fail', str(err[1])))

class ReportingTestRunner(DiscoverRunner):
    def get_resultclass(self):
        return ReportingTestResult

    def run_suite(self, suite, **kwargs):
        runner = TextTestRunner(
            verbosity=self.verbosity,
            failfast=self.failfast,
            resultclass=self.get_resultclass(),
        )
        result = runner.run(suite)
        
        # Ensure reports directory exists
        report_dir = r"p:\Fusion\backend\Fusion\FusionIIIT\applications\department\tests\reports"
        os.makedirs(report_dir, exist_ok=True)
        
        # Dump to CSV
        log_file = os.path.join(report_dir, 'Test_Execution_Log.csv')
        fieldnames = ['Test ID', 'Source ID', 'Category', 'Scenario', 'Preconditions', 'Input / Action', 'Expected Result', 'Actual Result', 'Status', 'Evidence', 'Tester']
        
        with open(log_file, mode='w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            for row in result.recorded_tests:
                writer.writerow(row)
                
        print(f"\n[+] Test execution report aggressively intercepted and written to {log_file}")
        return result
