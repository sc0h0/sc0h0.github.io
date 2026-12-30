import unittest
from unittest.mock import patch
import check


class DomainTest(unittest.TestCase):
    def test_page(self):
        for title, expected in [('Scott Horvath – State Farm Agent','agent'),
                                ('Scott Horvath – My blog','other'),
                                ('Just a moment...', 'unknown')]:
            with patch('check.read',return_value=(200,'text/html',f'<title>{title}</title>'.encode())):
                self.assertEqual(check.homepage(),expected)

    def test_registry(self):
        ok = (200,'application/rdap+json',b'{"objectClassName":"domain","ldhName":"SCOTTHORVATH.COM"}')
        control = (200,'application/rdap+json',b'{"objectClassName":"domain","ldhName":"VERISIGN.COM"}')
        absent = (404,'application/rdap+json',b'')
        for responses,expected in [
            ([ok],'registered'), ([absent,control,absent],'possible'),
            ([absent,control,ok],'unknown'), ([absent,absent],'unknown'),
            ([(404,'text/html',b'Not found')],'unknown'),
            ([(429,'application/json',b'{}')],'unknown'), ([TimeoutError()],'unknown')]:
            with patch('check.read',side_effect=responses), patch('check.time.sleep'):
                self.assertEqual(check.registry(),expected)

    def test_signal(self):
        def run(*states):
            return check.signal([dict(day=str(i),registry=s) for i,s in enumerate(states)])
        self.assertIsNone(run('registered','unknown'))
        self.assertEqual(run('registered','possible','unknown','possible'),'1')
        self.assertEqual(run('possible','registered','possible'),'2')

    def test_notification(self):
        with patch('check.LOG') as log, patch('check.subprocess.check_output') as listing, patch('check.subprocess.run') as create:
            log.read_text.return_value='[{"day":"2026-10-10","registry":"possible"}]'
            listing.return_value=''
            check.notify()
            args=create.call_args.args[0]
            self.assertIn('@sc0h0',args[-1])
            self.assertEqual(args[args.index('--assignee')+1],'sc0h0')
            listing.return_value=args[args.index('--title')+1]
            check.notify()
            create.assert_called_once()
