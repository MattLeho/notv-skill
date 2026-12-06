import importlib.util
from pathlib import Path
import unittest
spec = importlib.util.spec_from_file_location('declare', Path(__file__).parents[1] / 'skills/notv/scripts/declare.py')
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
class Validation(unittest.TestCase):
 def details(self):
  return dict(confirmed_statement=True,title='Mr',initials='A',last_name='Example',email='test@example.com',house='10',postcode='SW1A 2AA')
 def test_current_confirmation_required(self):
  for value in (False, None, 'true', 1):
   data=self.details(); data['confirmed_statement']=value
   with self.assertRaises(ValueError): m.validate(data)
 def test_real_date_required(self):
  data=self.details(); data.update(expect_to_watch_within_year='Yes',expected_start_date='31/02/2027')
  with self.assertRaises(ValueError): m.validate(data)
 def test_ambiguous_address_not_guessed(self):
  with self.assertRaises(ValueError): m.fill_declaration(None,self.details(),'wrong',['one','two'])
 def test_cookie_rejection_failure_stops(self):
  class Locator:
   def click(self,**kwargs): pass
   def wait_for(self,**kwargs): pass
  class Context:
   def cookies(self): return [{'name':'OptanonConsent','value':'groups=C0001%3A1%2CC0004%3A1'}]
  class Page:
   context=Context()
   def locator(self,x): return Locator()
   def wait_for_function(self,x): pass
   def evaluate(self,x): return "groups=C0001%3A1%2CC0004%3A1"
  with self.assertRaises(RuntimeError): m.reject_cookies(Page())
if __name__=='__main__': unittest.main()
