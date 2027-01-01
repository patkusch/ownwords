import datetime
import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from ownwords import claims, facts, plain, quirks, tells  # noqa: E402
from ownwords.cli import check  # noqa: E402


def kinds(before, after):
    return {f["kind"] for f in check(before, after)["fail"] + check(before, after)["review"]}


class Facts(unittest.TestCase):
    def test_millions_and_billions_without_a_currency_sign(self):
        self.assertEqual(facts.compare("Sales hit 2.5m units.", "Sales hit 2.5 million units."), [])
        self.assertEqual(facts.compare("It has 3bn users.", "It has 3 billion users."), [])
        self.assertTrue(facts.compare("The wall is 2.5m tall.", "The wall is 2.5 million tall."))

    def test_fy24_is_2024(self):
        self.assertEqual(facts.compare("Revenue grew in FY24.", "Revenue grew in fiscal 2024."), [])
        self.assertTrue(facts.compare("Revenue grew in FY24.", "Revenue grew in fiscal 2025."))

    def test_a_short_year_after_in_or_since(self):
        self.assertEqual(facts.compare("It began in '99.", "It began in 1999."), [])
        self.assertEqual(facts.compare("Open since ’05.", "Open since 2005."), [])
        self.assertTrue(facts.compare("It began in '99.", "It began in 1998."))

    def test_the_90s_without_an_apostrophe(self):
        self.assertEqual(facts.compare("It was built in the late 90s.", "It was built in the late 1990s."), [])
        self.assertEqual(facts.compare("Music of the 80s.", "Music of the 1980s."), [])
        self.assertTrue(facts.compare("She is in her 30s.", "She is in her 1930s."))

    def test_dotted_short_forms(self):
        self.assertEqual(facts.compare("The U.S. economy grew.", "The US economy grew."), [])
        self.assertEqual(facts.compare("It left the E.U. in 2020.", "It left the EU in 2020."), [])
        self.assertTrue(facts.compare("The U.S. economy grew.", "The UK economy grew."))

    def test_a_link_with_the_start_left_off(self):
        self.assertEqual(facts.compare("See https://example.org/a.", "See example.org/a."), [])
        self.assertEqual(facts.compare("See example.org/a.", "See https://example.org/a."), [])
        self.assertTrue(facts.compare("See https://example.org/a.", "See example.org/b."))

    def test_pc_after_a_number_is_percent(self):
        self.assertEqual(facts.compare("Sales rose 3 pc.", "Sales rose 3%."), [])
        self.assertEqual(facts.compare("Sales rose 3pc.", "Sales rose 3 per cent."), [])
        self.assertTrue(facts.compare("We bought 3 PCs.", "We bought 3% of them."))

    def test_a_name_with_a_curly_or_straight_apostrophe(self):
        self.assertEqual(facts.compare("He met O’Brien.", "He met O'Brien."), [])
        self.assertTrue(facts.compare("He met O’Brien.", "He met O'Neill."))

    def test_5p_is_pence_and_5_bucks_is_dollars(self):
        self.assertEqual(facts.compare("Each costs 5p.", "Each costs 5 pence."), [])
        self.assertEqual(facts.compare("It cost 5 bucks.", "It cost $5."), [])
        self.assertEqual(facts.compare("Doors open at 5pm.", "Doors open at 5 pm."), [])
        self.assertTrue(facts.compare("Each costs 5p.", "Each costs 6 pence."))

    def test_roman_numerals_after_phase_or_war(self):
        self.assertEqual(facts.compare("Phase II starts now.", "Phase 2 starts now."), [])
        self.assertEqual(facts.compare("World War II ended.", "World War Two ended."), [])
        self.assertTrue(facts.compare("Phase II starts now.", "Phase 3 starts now."))
        self.assertIn("VIII", facts.extract("Henry VIII ruled.")["name"])

    def test_fraction_signs(self):
        self.assertEqual(facts.compare("Rates fell to 4.5%.", "Rates fell to 4½%."), [])
        self.assertEqual(facts.compare("It took ½ hour.", "It took half an hour."), [])
        self.assertEqual(facts.compare("¾ of staff agreed.", "Three quarters of staff agreed."), [])
        self.assertTrue(facts.compare("Rates fell to 4½%.", "Rates fell to 4%."))

    def test_the_nineties_in_words(self):
        self.assertEqual(facts.compare("It was the 1990s.", "It was the nineties."), [])
        self.assertEqual(facts.compare("In the late '80s it grew.", "In the late eighties it grew."), [])
        self.assertTrue(facts.compare("She is in her nineties.", "She is in the 1990s."))
        self.assertEqual(check("It was the 1990s.", "It was the nineties.")["verdict"], "pass")

    def test_half_a_percent_and_half_in_words(self):
        self.assertEqual(facts.compare("Growth was 0.5%.", "Growth was half a percent."), [])
        self.assertTrue(facts.compare("Growth was 1.5%.", "Growth was half a percent."))
        self.assertEqual(check("It was 50 percent.", "It was half.")["verdict"], "pass")

    def test_a_dot_time_after_at(self):
        self.assertEqual(facts.compare("The meeting is at 10.30.", "The meeting is at 10:30."), [])
        self.assertEqual(facts.compare("Open until 17.45 daily.", "Open until 5:45pm daily."), [])
        self.assertTrue(facts.compare("The meeting is at 10.30.", "The meeting is at 11:30."))
        self.assertIn("10.3", facts.extract("It rose to 10.30 points.")["number"])

    def test_a_changed_initial(self):
        self.assertIn("initial-changed", kinds("J. Smith wrote it.", "K. Smith wrote it."))
        self.assertEqual(kinds("J. Smith wrote it.", "Smith wrote it."), set())
        self.assertEqual(kinds("J. R. Smith wrote it.", "J. Smith wrote it."), set())
        self.assertEqual(kinds("J.R. Smith wrote it.", "J. R. Smith wrote it."), set())

    def test_a_range_of_short_months(self):
        self.assertEqual(facts.compare("It ran Jan-Mar 2025.", "It ran from January to March 2025."), [])
        self.assertTrue(facts.compare("It ran Jan-Mar 2025.", "It ran from January to April 2025."))

    def test_in_the_afternoon_and_morning(self):
        self.assertEqual(facts.compare("Meet at 2 in the afternoon.", "Meet at 2pm."), [])
        self.assertEqual(facts.compare("Meet at 9 in the morning.", "Meet at 9am."), [])
        self.assertEqual(facts.compare("Meet at 7.30 in the evening.", "Meet at 19:30."), [])
        self.assertTrue(facts.compare("Meet at 9 in the morning.", "Meet at 9pm."))

    def test_teen_ordinals_in_words(self):
        self.assertEqual(facts.compare("The 19th century saw it.", "The nineteenth century saw it."), [])
        self.assertEqual(facts.compare("It is the 20th anniversary.", "It is the twentieth anniversary."), [])
        self.assertTrue(facts.compare("The 19th century saw it.", "The eighteenth century saw it."))

    def test_a_slash_date_that_can_only_be_one_day(self):
        self.assertEqual(facts.compare("Due 31/12/2025.", "Due 31 December 2025."), [])
        self.assertEqual(facts.compare("Due 12/31/2025.", "Due December 31, 2025."), [])
        self.assertTrue(facts.compare("Due 31/12/2025.", "Due 30 December 2025."))
        self.assertTrue(facts.compare("Due 5/3/2025.", "Due 5 March 2025."))   # could be May

    def test_a_season_before_a_year(self):
        self.assertTrue(facts.compare("It opened in spring 2024.", "It opened in autumn 2024."))
        self.assertEqual(facts.compare("It opens in fall 2025.", "It opens in autumn 2025."), [])
        self.assertEqual(facts.compare("It opened in the spring.", "It opened in the summer."), [])   # no year: not read

    def test_in_may_at_the_start_of_a_sentence(self):
        self.assertIn("may", facts.extract("In May prices rose.")["date"])
        self.assertNotIn("may", facts.extract("It may rise. In may be a typo.")["date"])

    def test_featuring_is_not_a_name(self):
        from ownwords import facts
        before = "* **Authors:** Featuring Nadia Halabi, Tom Reece & many more!"
        self.assertNotIn("Featuring", facts.extract(before)["name"])
        self.assertIn("Nadia", facts.extract(before)["name"])

    def test_numbers_normalise(self):
        got = facts.extract("It cost $1,200, up 3.50% on 3 million users and twelve sites.")["number"]
        self.assertEqual(got, {"1200$", "3.5%", "3000000", "12"})

    def test_a_lost_minus_sign_is_a_changed_number(self):
        self.assertIn("number-lost", kinds("Profit was -5 million.", "Profit was 5 million."))
        self.assertIn("number-lost", kinds("It fell to −3%.", "It fell to 3%."))
        self.assertEqual(facts.extract("The low was -£40 and −2.5%.")["number"], {"-40£", "-2.5%"})

    def test_a_hyphen_between_numbers_or_after_a_word_is_not_a_minus(self):
        self.assertEqual(facts.extract("Ages 10-20 had COVID-19 and a 3 -4 split.")["number"],
                         {"10", "20", "19", "3", "-4"})

    def test_fractions_in_words_are_numbers(self):
        self.assertIn("number-lost", kinds("Half the staff left.", "A third of the staff left."))
        self.assertIn("number-lost", kinds("A quarter of sales.", "A fifth of sales."))
        self.assertEqual(facts.extract("Two thirds agreed and half left; a quarter stayed.")["number"],
                         {"2/3", "1/2", "1/4"})
        # a third place or a fifth attempt is not a fraction: it is 3rd and 5th
        self.assertEqual(facts.extract("She came third on her fifth try.")["number"], {"3", "5"})

    def test_money_shorthand_matches_the_number_written_out(self):
        for before, after in (("Budget of £10k.", "Budget of £10,000."), ("It raised $2m.", "It raised $2 million."),
                              ("A €3bn fund.", "A €3 billion fund."), ("A $1.5M round.", "A $1,500,000 round.")):
            self.assertEqual(kinds(before, after), set(), before)
        self.assertIn("number-lost", kinds("It raised $2m.", "It raised $3m."))
        # without a currency sign, 5k may be a run and 2m may be metres: read the number only
        self.assertEqual(facts.extract("A 5k run and a 2m wall.")["number"], {"5", "2"})
        self.assertEqual(facts.extract("A 10km walk at 25mph.")["number"], {"10", "25"})

    def test_one_or_a_hundred_thousand_or_million_is_a_number(self):
        for before, after in (("One hundred people came.", "100 people came."),
                              ("A million users signed up.", "1,000,000 users signed up."),
                              ("A thousand dollars.", "1,000 dollars.")):
            self.assertEqual(kinds(before, after), set(), before)
        self.assertIn("number-lost", kinds("A million users.", "A billion users."))

    def test_compound_number_words_are_one_number(self):
        self.assertEqual(facts.extract("Twenty-five people and forty two thousand sites.")["number"], {"25", "42000"})
        self.assertEqual(kinds("Twenty-five people came.", "25 people came."), set())
        self.assertIn("number-lost", kinds("Twenty-five people came.", "Twenty-six people came."))

    def test_a_currency_word_after_a_number_word_counts(self):
        self.assertEqual(kinds("It cost five dollars.", "It cost 5 dollars."), set())
        self.assertEqual(kinds("Ten pounds each.", "10 pounds each."), set())
        self.assertIn("number-lost", kinds("It cost five dollars.", "It cost five euros."))

    def test_quotations_in_single_quotes(self):
        self.assertIn("quote-lost", kinds("She said 'we will ship'.", "She said 'we might ship'."))
        self.assertIn("quote-lost", kinds("She said ‘we don’t ship’.", "She said ‘we do ship’."))
        self.assertEqual(facts.extract("He said 'we don't ship' today.")["quote"], {"we don't ship"})
        # apostrophes are not quotation marks
        self.assertEqual(facts.extract("Ana's team and the teams' work, in the '90s, rock 'n' roll.")["quote"], set())

    def test_an_iso_date_and_the_same_date_in_words_match(self):
        for after in ("Due on 3 March 2025.", "Due on March 3, 2025.", "Due on 3 Mar 2025."):
            self.assertEqual(kinds("Due on 2025-03-03.", after), set(), after)
        self.assertEqual(kinds("Opens 2026-05-14.", "Opens 14 May 2026."), set())
        self.assertIn("number-lost", kinds("Due on 2025-03-03.", "Due on 4 March 2025."))
        self.assertIn("date-lost", kinds("Due on 2025-03-03.", "Due on 3 April 2025."))
        self.assertIn("number-lost", kinds("Due on 2025-03-03.", "Due on 2025-03-04."))

    def test_a_dozen_is_twelve(self):
        self.assertEqual(kinds("A dozen eggs.", "Twelve eggs."), set())
        self.assertIn("number-lost", kinds("A dozen eggs.", "Ten eggs."))
        self.assertEqual(facts.extract("Dozens of people came.")["number"], set())   # many, not a count

    def test_the_same_time_written_two_ways_matches(self):
        for before, after in (("At 3pm.", "At 15:00."), ("At 3 p.m.", "At 3pm."), ("At 10:30am.", "At 10:30."),
                              ("At 12am.", "At 00:00."), ("At 12:15pm.", "At 12:15.")):
            self.assertEqual(kinds(before, after), set(), before)
        self.assertIn("time-lost", kinds("At 3pm.", "At 4pm."))
        self.assertIn("time-lost", kinds("At 3pm.", "At 3am."))

    def test_noon_and_midnight_are_times(self):
        self.assertEqual(kinds("We meet at noon.", "We meet at 12pm."), set())
        self.assertEqual(kinds("It shuts at midnight.", "It shuts at 00:00."), set())
        self.assertIn("time-lost", kinds("We meet at noon.", "We meet at midnight."))
        self.assertEqual(facts.extract("We met in the afternoon.")["time"], set())

    def test_pct_is_per_cent(self):
        self.assertEqual(kinds("Sales rose 12 pct.", "Sales rose 12%."), set())
        self.assertEqual(kinds("Sales rose 12pct.", "Sales rose 12 percent."), set())
        self.assertIn("number-lost", kinds("Sales rose 12 pct.", "Sales rose 12 points."))

    def test_us_dollars_are_dollars(self):
        self.assertEqual(kinds("It cost $40.", "It cost US$40."), set())
        self.assertEqual(kinds("It cost US$40.", "It cost 40 dollars."), set())
        self.assertIn("number-lost", kinds("It cost US$40.", "It cost US$50."))
        self.assertIn("US", facts.extract("The US team won.")["name"])

    def test_thousands_split_by_a_narrow_space(self):
        for gap in ("\u00a0", "\u2009", "\u202f"):
            self.assertEqual(kinds(f"It has 1{gap}200 staff.", "It has 1,200 staff."), set(), repr(gap))
        self.assertIn("number-lost", kinds("It has 1\u00a0200 staff.", "It has 1,300 staff."))
        # an ordinary space still separates two numbers
        self.assertEqual(facts.extract("In 2020 300 staff left.")["number"], {"2020", "300"})

    def test_twice_is_two_times(self):
        self.assertIn("number-added", kinds("We met once a week.", "We met twice a week."))
        self.assertIn("number-lost", kinds("We met twice a week.", "We met three times a week."))
        self.assertEqual(kinds("We met twice a week.", "We met two times a week."), set())
        self.assertEqual(kinds("It ran thrice.", "It ran three times."), set())
        # "once" often means "when", so it is not read as a number
        self.assertEqual(kinds("Once it opens, we go.", "When it opens, we go."), set())

    def test_a_fraction_in_digits_is_one_number(self):
        self.assertEqual(kinds("Half (1/2) of staff left.", "Half of staff left."), set())
        self.assertEqual(kinds("3/4 of staff left.", "Three quarters of staff left."), set())
        self.assertIn("number-lost", kinds("1/3 of staff left.", "1/4 of staff left."))
        self.assertEqual(facts.extract("A 50/50 split, open 24/7.")["number"], {"50"})

    def test_a_euro_amount_with_a_decimal_comma(self):
        self.assertEqual(kinds("A coffee is €3,50.", "A coffee is €3.50."), set())
        self.assertIn("number-lost", kinds("A coffee is €3,50.", "A coffee is €3.60."))
        self.assertEqual(facts.extract("It cost €3,500.")["number"], {"3500€"})

    def test_capitals_in_a_link_address_do_not_matter_but_in_the_path_they_do(self):
        self.assertEqual(kinds("See https://Example.COM/x.", "See https://example.com/x."), set())
        self.assertEqual(kinds("See HTTPS://example.com/x.", "See https://example.com/x."), set())
        self.assertIn("link-lost", kinds("See https://example.com/Report.", "See https://example.com/report."))

    def test_a_www_link_matches_the_same_link_written_in_full(self):
        for full in ("https://www.example.com/a", "http://www.example.com/a"):
            self.assertEqual(kinds("See www.example.com/a.", f"See {full}."), set(), full)
            self.assertEqual(kinds(f"See {full}.", "See www.example.com/a."), set(), full)
        self.assertEqual(kinds("See WWW.Example.com/a.", "See www.example.com/a."), set())
        self.assertIn("link-lost", kinds("See www.example.com/a.", "See https://www.example.com/b."))
        self.assertIn("link-lost", kinds("See www.example.com.", "See https://example.com."))
        self.assertIn("link-lost", kinds("See http://www.example.com.", "See https://www.example.com."))

    def test_a_short_decade_matches_the_full_one(self):
        for after in ("Sales grew in the '90s.", "Sales grew in the ’90s.", "Sales grew in the ‘90s."):
            self.assertEqual(kinds("Sales grew in the 1990s.", after), set(), after)
        self.assertIn("number-lost", kinds("Sales grew in the 1980s.", "Sales grew in the '90s."))
        self.assertIn("number-lost", kinds("Sales grew in the 1890s.", "Sales grew in the '90s."))
        self.assertIn("number-lost", kinds("Sales grew in the 2020s.", "Sales grew in the '20s."))
        self.assertIn("number-lost", kinds("They were in their 90s.", "They were in the 1990s."))

    def test_half_a_million_is_500000(self):
        self.assertEqual(kinds("Half a million users.", "500,000 users."), set())
        self.assertEqual(kinds("Half a billion dollars.", "500,000,000 dollars."), set())
        self.assertIn("number-lost", kinds("Half a million users.", "A million users."))

    def test_a_range_shares_its_per_cent_sign(self):
        for after in ("Up 5% to 10%.", "Up 5%-10%.", "Up between 5% and 10%."):
            self.assertEqual(kinds("Up 5-10%.", after), set(), after)
        self.assertEqual(kinds("Up 5 to 10 percent.", "Up 5% to 10%."), set())
        self.assertIn("number-lost", kinds("Up 5-10%.", "Up 5-12%."))
        self.assertEqual(kinds("Up between 5 and 10%.", "Up 5% to 10%."), set())
        self.assertEqual(facts.extract("Ages 10-20 and 30%.")["number"], {"10", "20", "30%"})

    def test_currency_codes_match_currency_signs(self):
        for code, sign in (("USD", "$"), ("GBP", "£"), ("EUR", "€")):
            self.assertEqual(kinds(f"It cost {code} 40.", f"It cost {sign}40."), set(), code)
            self.assertEqual(kinds(f"It cost 40 {code}.", f"It cost {sign}40."), set(), code)
            self.assertEqual(kinds(f"It cost {code}40.", f"It cost {sign}40."), set(), code)
        self.assertIn("number-lost", kinds("It cost USD 40.", "It cost €40."))
        self.assertIn("EUR", facts.extract("The EUR team met.")["name"])

    def test_two_hundred_and_five_is_one_number(self):
        self.assertEqual(kinds("Two hundred and five people came.", "205 people came."), set())
        self.assertEqual(kinds("Three hundred twenty-two people came.", "322 people came."), set())
        self.assertIn("number-lost", kinds("Two hundred and five people came.", "Two hundred and six people came."))
        # "two hundred and five thousand" is left as it was read before
        self.assertEqual(facts.extract("Two hundred and ten people.")["number"], {"210"})
        self.assertEqual(kinds("One hundred and one rooms.", "101 rooms."), set())

    def test_a_company_ending_is_not_a_name_of_its_own(self):
        self.assertEqual(kinds("Acme Inc. paid the bill.", "Acme paid the bill."), set())
        self.assertEqual(kinds("Acme Ltd paid the bill.", "Acme Limited paid the bill."), set())
        self.assertEqual(kinds("Acme Corp. and Bolt LLC paid.", "Acme and Bolt paid."), set())
        self.assertEqual(kinds("The bill went to Acme Inc. on Monday.", "The bill went to Acme on Monday."), set())
        self.assertIn("name-lost", kinds("The bill went to Acme Ltd today.", "The bill went to Bolt Ltd today."))

    def test_twenty_first_is_21st(self):
        self.assertEqual(kinds("In the twenty-first century.", "In the 21st century."), set())
        self.assertEqual(kinds("Her thirty second birthday.", "Her 32nd birthday."), set())
        self.assertIn("number-lost", kinds("In the twenty-first century.", "In the 20th century."))
        self.assertEqual(facts.extract("First, we met. A second later it rang.")["number"], set())

    def test_doubled_and_tripled_are_numbers(self):
        self.assertIn("number-lost", kinds("Sales doubled last year.", "Sales tripled last year."))
        self.assertEqual(kinds("A threefold rise.", "A 3x rise."), set())
        self.assertEqual(kinds("Sales tripled.", "Sales rose threefold."), set())
        self.assertEqual(kinds("Costs doubled.", "Costs rose twofold."), set())
        # "double-check" and "a double room" are not counts
        self.assertEqual(facts.extract("Double-check the double room.")["number"], set())

    def test_3_30pm_with_a_dot_is_a_time(self):
        self.assertEqual(kinds("We meet at 3.30pm.", "We meet at 3:30pm."), set())
        self.assertEqual(kinds("We meet at 3.30 p.m.", "We meet at 15:30."), set())
        self.assertIn("time-lost", kinds("We meet at 3.30pm.", "We meet at 3.45pm."))
        # without am or pm, 3.30 may be a price or a measure, so it stays a number
        self.assertEqual(facts.extract("It cost 3.30 today.")["time"], set())

    def test_three_o_clock_is_a_time(self):
        self.assertEqual(kinds("We meet at 3 o'clock.", "We meet at 3:00."), set())
        self.assertEqual(kinds("We meet at 3 o’clock.", "We meet at 3:00."), set())
        self.assertIn("time-lost", kinds("We meet at 3 o'clock.", "We meet at 4:00."))

    def test_bc_and_bce_are_the_same_era(self):
        self.assertEqual(kinds("It was built in 300 BC.", "It was built in 300 BCE."), set())
        self.assertEqual(kinds("It fell in AD 410.", "It fell in 410 CE."), set())
        self.assertIn("number-lost", kinds("It was built in 300 BC.", "It was built in 300 AD."))
        self.assertIn("BBC", facts.extract("The BBC said so in 1990.")["name"])

    def test_minus_in_words_is_a_minus_sign(self):
        self.assertEqual(kinds("It was minus 5 degrees.", "It was -5 degrees."), set())
        self.assertIn("number-lost", kinds("It was minus 5 degrees.", "It was 5 degrees."))
        # "10 minus 3" is a sum, not a minus 3
        self.assertEqual(facts.extract("Take 10 minus 3.")["number"], {"10", "3"})

    def test_zero_is_a_number(self):
        self.assertEqual(kinds("We had zero errors.", "We had 0 errors."), set())
        self.assertIn("number-lost", kinds("We had zero errors.", "We had 2 errors."))

    def test_bn_with_a_space_and_tn_are_read(self):
        self.assertEqual(kinds("It raised $3 bn.", "It raised $3 billion."), set())
        self.assertEqual(kinds("A $1tn debt.", "A $1 trillion debt."), set())
        self.assertEqual(kinds("A £2 m grant.", "A £2 million grant."), set())
        self.assertIn("number-lost", kinds("It raised $3 bn.", "It raised $3 m."))
        self.assertEqual(facts.extract("A 3 m wall.")["number"], {"3"})

    def test_a_decimal_comma_before_a_per_cent_sign(self):
        self.assertEqual(kinds("Prices rose 3,5%.", "Prices rose 3.5%."), set())
        self.assertEqual(kinds("Prices rose 12,25 %.", "Prices rose 12.25%."), set())
        self.assertIn("number-lost", kinds("Prices rose 3,5%.", "Prices rose 3.6%."))
        self.assertEqual(facts.extract("It hit 1,500% growth.")["number"], {"1500%"})

    def test_short_day_names_are_days(self):
        self.assertEqual(kinds("We meet on Mon 3 March.", "We meet on Monday 3 March."), set())
        self.assertEqual(facts.extract("Shut on Tue, Thurs and Sat this month.")["date"],
                         {"tuesday", "thursday", "saturday"})
        self.assertIn("date-lost", kinds("We meet on Mon 3 March.", "We meet on Tuesday 3 March."))
        self.assertEqual(kinds("Open Mon to Fri.", "Open Monday to Friday."), set())
        for words in ("The sun was out.", "Sat on it, she smiled.", "Sun Microsystems paid.", "Mon Dieu, said Ana."):
            self.assertEqual(facts.extract(words)["date"], set(), words)

    def test_q3_is_the_third_quarter(self):
        self.assertEqual(kinds("Sales rose in Q3 2024.", "Sales rose in the third quarter of 2024."), set())
        self.assertEqual(kinds("Sales rose in Q3 2024.", "Sales rose in the 3rd quarter of 2024."), set())
        self.assertIn("date-lost", kinds("Sales rose in Q3 2024.", "Sales rose in Q4 2024."))
        self.assertIn("date-lost", kinds("Sales rose in Q3 2024.", "Sales rose in the fourth quarter of 2024."))

    def test_fy2024_is_fiscal_year_2024(self):
        self.assertEqual(kinds("Profit rose in FY2024.", "Profit rose in fiscal year 2024."), set())
        self.assertEqual(kinds("Profit rose in FY 2024.", "Profit rose in the 2024 financial year."), set())
        self.assertIn("number-lost", kinds("Profit rose in FY2024.", "Profit rose in FY2025."))
        self.assertEqual(kinds("Profit rose in FY24.", "Profit rose in FY24."), set())

    def test_quotations_in_guillemets_and_german_quotes(self):
        self.assertIn("quote-lost", kinds("Elle a dit «nous viendrons demain».", "Elle a dit «nous viendrons»."))
        self.assertIn("quote-lost", kinds("Er sagte „wir kommen morgen“.", "Er sagte „wir kommen“."))
        self.assertIn("quote-lost", kinds("Er sagte »wir kommen morgen«.", "Er sagte »wir kommen«."))
        self.assertEqual(kinds("She said « we will ship soon ».", "She said \"we will ship soon\"."), set())
        self.assertEqual(facts.extract("She said “we will” and “we can”.")["quote"], {"we will", "we can"})

    def test_a_citation_range_with_any_dash_matches(self):
        self.assertEqual(kinds("As shown [3-5].", "As shown [3–5]."), set())
        self.assertEqual(kinds("As shown [3—5].", "As shown [3-5]."), set())
        self.assertIn("citation-lost", kinds("As shown [3-5].", "As shown [3-6]."))

    def test_an_at_handle_is_a_name(self):
        self.assertIn("name-lost", kinds("Ask @patkusch for help.", "Ask @patkush for help."))
        self.assertEqual(kinds("Ask @patkusch for help.", "For help, ask @patkusch."), set())
        self.assertEqual(facts.extract("Mail ana@example.com today.")["name"], set())
        self.assertEqual(facts.extract("Meet @ 5pm.")["name"], set())

    def test_a_short_year_range_is_two_years(self):
        self.assertEqual(kinds("Sales fell in 2019-20.", "Sales fell from 2019 to 2020."), set())
        self.assertEqual(kinds("The 1998–99 season.", "The 1998 to 1999 season."), set())
        self.assertIn("number-lost", kinds("Sales fell in 2019-20.", "Sales fell from 2019 to 2021."))
        self.assertEqual(facts.extract("Ages 10-20 and 2019-15.")["number"], {"10", "20", "2019", "15"})

    def test_1_5k_with_a_decimal_is_thousands(self):
        self.assertEqual(kinds("About 1.5k fans came.", "About 1,500 fans came."), set())
        self.assertEqual(kinds("About 2.5K fans came.", "About 2,500 fans came."), set())
        self.assertIn("number-lost", kinds("About 1.5k fans came.", "About 1,600 fans came."))
        # a whole number with k and no currency sign may be a run: still read as it is
        self.assertEqual(facts.extract("A 5k run.")["number"], {"5"})

    def test_a_temperature_written_out_matches(self):
        for after in ("It was 20 degrees Celsius in the shade at noon.", "It was 20℃ in the shade at noon.",
                      "It was 20 degrees C in the shade at noon."):
            self.assertEqual(kinds("It was 20°C in the shade at noon.", after), set(), after)
        self.assertEqual(kinds("It was 70°F in the shade.", "It was 70 degrees Fahrenheit in the shade."), set())
        self.assertIn("number-lost", kinds("It was 20°C in the shade.", "It was 20°F in the shade."))
        self.assertIn("number-lost", kinds("It was 20°C in the shade.", "It was 25°C in the shade."))

    def test_a_money_range_shares_its_currency_sign(self):
        self.assertEqual(kinds("Tickets cost $5-10.", "Tickets cost $5 to $10."), set())
        self.assertEqual(kinds("Tickets cost £5–10 each.", "Tickets cost £5 to £10 each."), set())
        self.assertEqual(kinds("Salaries of $5k-10k.", "Salaries of $5,000 to $10,000."), set())
        self.assertIn("number-lost", kinds("Tickets cost $5-10.", "Tickets cost $5 to $12."))
        self.assertEqual(facts.extract("It cost $5 for 10 days.")["number"], {"5$", "10"})

    def test_ordinal_word_alone_is_a_number(self):
        self.assertEqual(facts.extract("He finished third.")["number"], {"3"})
        self.assertFalse(check("He finished third.", "He finished 3rd.")["fail"])
        kinds = {f["kind"] for f in check("He finished third.", "He finished fourth.")["fail"]}
        self.assertIn("number-lost", kinds)
        self.assertEqual(facts.extract("A third of staff left.")["number"], {"1/3"})
        self.assertEqual(facts.extract("Third, we left.")["number"], set())

    def test_per_cent_and_the_percent_sign_are_not_new_wording(self):
        for before, after in (("It is 40 percent.", "It is 40 per cent."), ("It is 40%.", "It is 40 percent."),
                              ("It is 40 per cent.", "It is 40%.")):
            self.assertEqual(check(before, after)["verdict"], "pass", after)

    def test_half_past_and_quarter_to_are_clock_times(self):
        self.assertEqual(check("We met at 9:30am.", "We met at half past nine.")["verdict"], "pass")
        self.assertEqual(check("We met at 8:45.", "We met at quarter to nine.")["verdict"], "pass")
        self.assertIn("time-added", {f["kind"] for f in check("We met at 9:30.", "We met at half past ten.")["fail"]})

    def test_a_part_matches_the_same_share_in_percent(self):
        for before, after in (("Prices rose 50%.", "Prices rose by half."), ("A third left.", "33% left."),
                              ("25% left.", "A quarter left.")):
            self.assertEqual(check(before, after)["verdict"], "pass", after)
        self.assertIn("number-added", kinds("A quarter left.", "30% left."))

    def test_one_in_four_is_a_quarter(self):
        for after in ("About 25% of people.", "About one in four people.", "About one out of four people."):
            self.assertEqual(check("About 1 in 4 people.", after)["verdict"], "pass", after)
        self.assertIn("number-added", kinds("About 1 in 4 people.", "About 1 in 5 people."))
        self.assertEqual(check("Up 2 in 3 days.", "Up 2 within 3 days.")["verdict"], "pass")

    def test_q1_and_first_quarter_are_the_same_words(self):
        self.assertEqual(check("In Q1 2024.", "In the first quarter of 2024.")["verdict"], "pass")
        self.assertEqual(check("Sales fell in the third quarter.", "Sales fell in Q3.")["verdict"], "pass")

    def test_went_up_turned_into_went_down_is_a_changed_direction(self):
        self.assertIn("direction-changed", kinds("Costs went up.", "Costs went down."))
        self.assertIn("direction-changed", kinds("Prices have gone up.", "Prices have fallen."))
        self.assertEqual(check("Costs went up.", "Costs rose.")["verdict"], "pass")

    def test_a_word_turned_into_its_opposite_with_un_or_in_fails(self):
        self.assertIn("opposite-word", kinds("The drug is effective.", "The drug is ineffective."))
        self.assertIn("opposite-word", kinds("It is unsafe for staff.", "It is safe for staff."))
        self.assertEqual(check("The plan is unclear.", "The plan is not clear.")["verdict"], "pass")
        self.assertEqual(check("Please inform staff.", "Please fill in the form.")["fail"], [])

    def test_40c_with_no_degree_sign_is_40_degrees(self):
        self.assertEqual(check("Temperatures hit 40C.", "Temperatures hit 40°C.")["verdict"], "pass")
        self.assertEqual(check("It was 70F out.", "It was 70°F out.")["verdict"], "pass")
        self.assertIn("number-added", kinds("Temperatures hit 40C.", "Temperatures hit 40F."))

    def test_and_a_half_and_dozens_are_one_number(self):
        self.assertEqual(facts.extract("It took two and a half hours.")["number"], {"2.5"})
        self.assertEqual(facts.extract("We hired 2 dozen staff.")["number"], {"24"})
        self.assertEqual(facts.extract("Half a dozen came.")["number"], {"6"})
        self.assertEqual(facts.extract("It raised 2 and a half million.")["number"], {"2500000"})

    def test_lbs_and_pounds_are_the_same_weight(self):
        self.assertEqual(check("It weighs 2 lbs.", "It weighs 2 pounds.")["verdict"], "pass")
        self.assertEqual(check("It weighs 2 pounds.", "It weighs 2 lb.")["verdict"], "pass")
        self.assertIn("number-added", kinds("It weighs 2 lbs.", "It weighs 3 pounds."))

    def test_cents_and_pence_are_money(self):
        for before, after in (("It costs $0.50.", "It costs 50 cents."), ("It costs 50 cents.", "It costs fifty cents."),
                              ("It costs £0.20.", "It costs twenty pence.")):
            self.assertEqual(check(before, after)["verdict"], "pass", after)
        self.assertIn("number-added", kinds("It costs 50 cents.", "It costs 60 cents."))

    def test_unit_short_forms_are_the_same_words(self):
        for before, after in (("He is 6ft.", "He is 6 feet."), ("It took 3 hrs.", "It took 3 hours."),
                              ("It took 3 mins.", "It took 3 minutes.")):
            self.assertEqual(check(before, after)["verdict"], "pass", after)

    def test_first_of_may_is_the_1st(self):
        self.assertEqual(facts.extract("We met on the first of May.")["number"], {"1"})
        self.assertEqual(facts.extract("We met on March second.")["number"], {"2"})
        self.assertEqual(facts.extract("At first, May came.")["number"], set())
        self.assertIn("number-added", kinds("We met on the first of May.", "We met on the second of May."))

    def test_both_ends_of_mon_fri_are_days(self):
        self.assertEqual(check("Open Mon-Fri.", "Open Monday to Friday.")["verdict"], "pass")
        self.assertIn("date-lost", kinds("Open Mon-Fri.", "Open Monday to Thursday."))
        self.assertEqual(facts.extract("Mid-Sun belt.")["date"], set())

    def test_a_fortnight_is_two_weeks(self):
        self.assertEqual(check("It took 2 weeks.", "It took a fortnight.")["verdict"], "pass")
        self.assertIn("number-added", kinds("It took 3 weeks.", "It took a fortnight."))

    def test_few_turned_into_many_is_a_changed_direction(self):
        self.assertIn("direction-changed", kinds("Few people agree.", "Many people agree."))
        self.assertIn("direction-changed", kinds("Most staff left.", "Few staff left."))

    def test_numbers_in_words_are_not_new_wording(self):
        for before, after in (("Up from 5 to 7.", "Up from five to seven."), ("On the 3rd.", "On the third."),
                              ("It is No. 1.", "It is number 1.")):
            self.assertEqual(check(before, after)["verdict"], "pass", after)

    def test_a_leading_zero_in_a_slash_date_is_the_same_date(self):
        self.assertEqual(check("On 01/02/2024.", "On 1/2/2024.")["verdict"], "pass")
        self.assertIn("date-added", kinds("On 01/02/2024.", "On 1/3/2024."))

    def test_number_inside_link_is_not_a_number(self):
        got = facts.extract("See https://example.org/v2/report-2024.pdf for more.")
        self.assertEqual(got["number"], set())
        self.assertEqual(got["link"], {"https://example.org/v2/report-2024.pdf"})

    def test_link_drops_trailing_full_stop(self):
        self.assertEqual(facts.extract("Go to https://a.example/x.")["link"], {"https://a.example/x"})

    def test_dates_and_times(self):
        got = facts.extract("We met on Tuesday 3 March 2025 at 10:30am, then on 2026-01-09.")
        self.assertEqual(got["date"], {"tuesday", "mar", "jan"})   # 2026-01-09 reads as 9 Jan 2026
        self.assertEqual(got["time"], {"10:30"})   # on the 24-hour clock

    def test_may_the_month(self):
        self.assertIn("may", facts.extract("It opens in May 2026.")["date"])
        self.assertNotIn("may", facts.extract("It may open soon.")["date"])

    def test_names_skip_sentence_starts(self):
        got = facts.extract("Yesterday the board met. Results were sent to Priya Raman at NASA.")["name"]
        self.assertEqual(got, {"Priya", "Raman", "NASA"})

    def test_two_word_name_at_sentence_start(self):
        self.assertIn("Marta", facts.extract("Marta Kowalczyk runs the bakery.")["name"])

    def test_name_with_possessive_is_still_there(self):
        self.assertEqual(facts.compare("We asked Fatima Noor.", "We took Fatima Noor's advice."), [])

    def test_heading_and_label_capitals_are_not_names(self):
        before = "**Key Features:**\n\nSubject: Update On Boiler Issues\n\nThe tool is fast."
        self.assertEqual(facts.extract(before)["name"], set())

    def test_sign_off_name_counts(self):
        self.assertEqual(facts.extract("Thanks for reading.\n\nPriya Raman")["name"], {"Priya", "Raman"})

    def test_citations(self):
        got = facts.extract("This is known [3, 4] and was repeated (Chen and Abara, 2024).")["citation"]
        self.assertEqual(got, {"[3,4]", "(Chen and Abara 2024)"})

    def test_one_as_word_or_digit(self):
        self.assertEqual(facts.compare("There was 1 delay.", "There was one delay."), [])

    def test_lost_and_added(self):
        found = {f["kind"] for f in facts.compare("Paid £40 to Kessler on 3 March.", "Paid £45 to Kesler on 3 April.")}
        self.assertEqual(found, {"number-lost", "number-added", "name-lost", "name-added",
                                 "date-lost", "date-added"})


class Claims(unittest.TestCase):
    def test_as_much_as_is_a_limit_on_a_figure(self):
        self.assertIn("roughly-removed", kinds("It cost as much as $5.", "It cost $5."))
        self.assertIn("roughly-removed", kinds("As many as 40 staff left.", "40 staff left."))

    def test_one_of_the_largest_is_a_limit(self):
        self.assertIn("limit-removed", kinds("Acme is one of the largest firms.", "Acme is the largest firm."))
        self.assertIn("limit-removed", kinds("Acme was among the first to sign.", "Acme was the first to sign."))
        self.assertEqual(kinds("One of the staff signed.", "A member of staff signed."), set())

    def test_as_many_as_is_not_a_how_often_word(self):
        self.assertEqual(kinds("As many as 40 staff left.", "Up to 40 staff left."), set())
        self.assertIn("how-often-removed", kinds("Many staff left.", "Staff left."))

    def test_thought_to_and_believed_to_are_doubt(self):
        self.assertIn("doubt-removed", kinds("The drug is thought to work.", "The drug works."))
        self.assertIn("doubt-removed", kinds("The site is believed to be Roman.", "The site is Roman."))
        self.assertEqual(kinds("The drug is thought to work.", "Experts think the drug is thought to work."), set())

    def test_dont_let_it_hold_you_back_is_a_slogan(self):
        from ownwords import claims
        before = "Don’t let the darkness hold you back! The light gives 800 lumens."
        self.assertFalse([f for f in claims.compare(before, "The light gives 800 lumens.")
                          if f["kind"] == "negation-changed"])
        self.assertTrue([f for f in claims.compare("Don't let staff hold the door.", "Let staff hold the door.")
                         if f["kind"] == "negation-changed"])

    def test_isnt_just_is_a_figure_of_speech(self):
        from ownwords import claims
        before = "But the real story isn’t just about the numbers. Staff sleep better."
        after = "Staff sleep better."
        self.assertFalse([f for f in claims.compare(before, after) if f["kind"] == "negation-changed"])
        # A real "isn't" still counts.
        self.assertTrue([f for f in claims.compare("The trial isn't over.", "The trial is over.")
                         if f["kind"] == "negation-changed"])

    def test_same_text_is_clean(self):
        text = "It may help some people, but about 40 did not respond."
        self.assertEqual(claims.compare(text, text), [])

    def test_hardly_and_barely_count_as_not(self):
        self.assertIn("negation-changed", kinds("It hardly rained.", "It rained."))
        self.assertIn("negation-changed", kinds("Staff barely used it.", "Staff used it."))
        self.assertNotIn("negation-changed", kinds("It hardly rained.", "It barely rained."))

    def test_dropping_only_unless_or_except_is_pointed_at(self):
        self.assertIn("limit-removed", kinds("Only Ana came to the meeting.", "Ana came to the meeting."))
        self.assertIn("limit-removed", kinds("Staff sign unless they are exempt.", "Staff sign."))
        self.assertIn("limit-removed", kinds("All staff except Bo signed.", "All staff signed."))
        self.assertNotIn("limit-removed", kinds("It is not only cheap but quick.", "It is cheap and quick."))
        self.assertNotIn("limit-removed", kinds("Only Ana came.", "Ana alone came, only her."))

    def test_no_dot_before_a_number_is_not_a_no(self):
        self.assertEqual(kinds("Room No. 5 is free.", "Room number 5 is free."), set())
        self.assertEqual(kinds("See no.12 for this.", "See number 12 for this."), set())
        self.assertIn("negation-changed", kinds("No. It is not free.", "It is free."))

    def test_nobody_and_nothing_count_as_not(self):
        self.assertIn("negation-changed", kinds("Nobody came to the meeting.", "Everybody came to the meeting."))
        self.assertIn("negation-changed", kinds("Nothing changed after the vote.", "Everything changed after the vote."))
        self.assertIn("negation-changed", kinds("It was found nowhere else.", "It was found elsewhere."))
        self.assertNotIn("negation-changed", kinds("Nobody came.", "No one came."))
        self.assertNotIn("negation-changed", kinds("The result was nothing short of amazing.", "The result was amazing."))

    def test_dropping_approx_c_tilde_or_or_so_is_caught(self):
        for before in ("Approx. 50 staff came.", "c. 50 staff came.", "~50 staff came.", "50 or so staff came.",
                       "Circa 50 staff came.", "Some 50 staff came."):
            self.assertIn("roughly-removed", kinds(before, "50 staff came."), before)
        self.assertEqual(kinds("~50 staff came.", "About 50 staff came."), set())
        self.assertEqual(kinds("Some staff came.", "Some staff came early."), set())

    def test_swapping_one_doubt_word_for_another_is_fine(self):
        self.assertEqual(claims.compare("It might rain.", "It may rain."), [])

    def test_doubt_removed(self):
        self.assertIn("doubt-removed", kinds("It may rain today.", "It will rain today."))

    def test_certainty_alone_is_a_review_point(self):
        result = check("The plan is sound.", "The plan is definitely sound.")
        self.assertEqual(result["verdict"], "review")

    def test_negation(self):
        self.assertIn("negation-changed", kinds("The test was passed.", "The test was not passed."))

    def test_the_most_is_not_a_count(self):
        self.assertEqual(claims.compare("It was the most useful change.", "It was a useful change."), [])
        self.assertIn("how-often-removed", kinds("Most staff agreed.", "Staff agreed."))

    def test_about_only_counts_before_a_figure(self):
        self.assertEqual(claims.compare("We talked about pricing.", "We discussed pricing."), [])

    def test_text_halved(self):
        long = " ".join(["The committee reviewed the plan in detail and agreed it."] * 6)
        self.assertIn("text-halved", kinds(long, "The committee agreed the plan."))


class Direction(unittest.TestCase):
    def test_supported_turned_into_opposed(self):
        self.assertIn("direction-changed", kinds("Staff supported the plan.", "Staff opposed the plan."))
        self.assertEqual(kinds("Staff supported the plan.", "Staff backed the plan."), set())

    def test_half_year_in_letters_and_words(self):
        self.assertEqual(kinds("Sales in H1 2025 rose.", "Sales in the first half of 2025 rose."), set())
        self.assertEqual(kinds("Sales in H2 2025 rose.", "Sales in the second half of 2025 rose."), set())
        self.assertIn("date-lost", kinds("Sales in H1 2025 rose.", "Sales in the second half of 2025 rose."))

    def test_steep_rise_turned_into_steep_fall(self):
        self.assertIn("direction-changed", kinds("Sales soared last year.", "Sales slumped last year."))
        self.assertIn("direction-changed", kinds("Prices rose by 5%.", "Prices plunged by 5%."))
        self.assertEqual(kinds("Sales soared last year.", "Sales jumped last year."), set())

    def test_opened_turned_into_closed(self):
        self.assertIn("direction-changed", kinds("The store opened in May.", "The store closed in May."))
        self.assertEqual(kinds("The store opened in May.", "The store launched in May."), set())

    def test_profit_turned_into_loss(self):
        self.assertIn("direction-changed", kinds("The firm made a profit last year.", "The firm made a loss last year."))
        self.assertEqual(kinds("The firm made a profit last year.", "The firm turned a profit last year."), set())

    def test_positive_turned_into_negative(self):
        self.assertIn("direction-changed", kinds("The result was positive.", "The result was negative."))
        self.assertEqual(kinds("The result was positive.", "The result was good and positive."), set())

    def test_majority_turned_into_minority(self):
        self.assertIn("direction-changed", kinds("A majority of staff agreed.", "A minority of staff agreed."))
        self.assertEqual(kinds("A majority of staff agreed.", "The majority of staff agreed."), set())

    def test_upheld_turned_into_overturned(self):
        self.assertIn("direction-changed", kinds("The court upheld the ruling.", "The court overturned the ruling."))
        self.assertEqual(kinds("The court upheld the ruling.", "The court upheld the earlier ruling."), set())

    def test_included_turned_into_excluded(self):
        self.assertIn("direction-changed", kinds("The test included adults.", "The test excluded adults."))
        self.assertEqual(kinds("The test included adults.", "The test included adults only."), set())

    def test_min_for_minutes_is_not_a_minimum(self):
        self.assertEqual(kinds("The fee is max 5 euros for 10 min.", "The fee is max 5 euros for 10 minutes."), set())

    def test_maximum_turned_into_minimum(self):
        self.assertIn("direction-changed", kinds("The maximum fee applies.", "The minimum fee applies."))
        self.assertEqual(kinds("The maximum fee applies.", "The maximum fee still applies."), set())

    def test_strengthen_turned_into_weaken(self):
        self.assertIn("direction-changed", kinds("The rules strengthen the law.", "The rules weaken the law."))
        self.assertEqual(kinds("The rules strengthen the law.", "The rules strengthen the old law."), set())

    def test_hired_turned_into_fired(self):
        self.assertIn("direction-changed", kinds("The firm hired 20 staff.", "The firm fired 20 staff."))
        self.assertIn("direction-changed", kinds("The firm recruited 20 staff.", "The firm laid off 20 staff."))

    def test_slightly_turned_into_sharply(self):
        self.assertIn("direction-changed", kinds("Sales rose slightly last year.", "Sales rose sharply last year."))
        self.assertEqual(kinds("Sales rose slightly last year.", "Sales rose a little last year."), set())

    def test_true_turned_into_false(self):
        self.assertIn("direction-changed", kinds("The claim is true.", "The claim is false."))
        self.assertIn("direction-changed", kinds("The figure was correct.", "The figure was incorrect."))
        self.assertEqual(kinds("The claim is true.", "The claim is correct."), set())

    def test_rose_turned_into_fell_is_pointed_at(self):
        result = check("Wait times rose by 15% after the change.", "After the change, wait times fell by 15%.")
        self.assertEqual(result["verdict"], "review")
        self.assertEqual([f["kind"] for f in result["review"]], ["direction-changed"])
        self.assertIn('"rose" before, "fell" after', result["review"][0]["detail"])

    def test_the_same_direction_in_other_words_is_left_alone(self):
        self.assertEqual(kinds("The change reduced wait times by 15%.", "Wait times fell by 15% after the change."), set())
        self.assertEqual(kinds("Costs rose and wait times fell.", "Wait times fell, and costs rose."), set())

    def test_better_turned_into_worse_is_pointed_at(self):
        self.assertIn("direction-changed", kinds("Results improved after the change.",
                                                 "Results worsened after the change."))
        self.assertIn("direction-changed", kinds("The new rota needs more staff.", "The new rota needs fewer staff."))

    def test_must_turned_into_may_is_pointed_at(self):
        self.assertIn("direction-changed", kinds("Staff must sign the form.", "Staff may sign the form."))
        self.assertIn("direction-changed", kinds("Signing is required for staff.", "Signing is optional for staff."))
        self.assertNotIn("direction-changed", kinds("Staff must sign the form.", "Staff have to sign the form."))

    def test_all_turned_into_some_is_pointed_at(self):
        self.assertIn("direction-changed", kinds("All staff left the site.", "Some staff left the site."))
        self.assertIn("direction-changed", kinds("The bus always stops here.", "The bus sometimes stops here."))
        self.assertNotIn("direction-changed", kinds("All staff left the site.", "Every member of staff left the site."))

    def test_more_than_turned_into_less_than_is_pointed_at(self):
        self.assertIn("direction-changed", kinds("Over 50 staff came to the meeting.", "Under 50 staff came to the meeting."))
        self.assertIn("direction-changed", kinds("More than 50 staff came.", "Less than 50 staff came."))
        self.assertIn("direction-changed", kinds("At least 50 staff came.", "At most 50 staff came."))
        self.assertNotIn("direction-changed", kinds("Over 50 staff came.", "More than 50 staff came."))
        self.assertNotIn("direction-changed", kinds("We walked over the bridge.", "We walked across the bridge."))

    def test_higher_turned_into_lower_is_pointed_at(self):
        self.assertIn("direction-changed", kinds("The tide was higher at the harbour.", "The tide was lower at the harbour."))
        self.assertNotIn("direction-changed", kinds("The tide was higher at the harbour.", "At the harbour the tide stood higher."))

    def test_faster_larger_and_longer_turned_round_are_pointed_at(self):
        for before, after in (("Deliveries now arrive faster.", "Deliveries now arrive slower."),
                              ("The new queue is longer on Mondays.", "The new queue is shorter on Mondays."),
                              ("The team grew larger last year.", "The team grew smaller last year.")):
            self.assertIn("direction-changed", kinds(before, after), before)

    def test_won_turned_into_lost_is_pointed_at(self):
        self.assertIn("direction-changed", kinds("The council won the appeal in March.", "The council lost the appeal in March."))
        self.assertNotIn("direction-changed", kinds("The council won the appeal in March.", "In March the appeal was won by the council."))

    def test_approved_turned_into_rejected_is_pointed_at(self):
        for before, after in (("The board approved the budget on Friday.", "The board rejected the budget on Friday."),
                              ("Visitors are allowed in the east wing.", "Visitors are banned in the east wing."),
                              ("The inspection passed in May.", "The inspection failed in May.")):
            self.assertIn("direction-changed", kinds(before, after), before)
        self.assertNotIn("direction-changed", kinds("The board approved the budget on Friday.", "On Friday the budget was approved."))

    def test_no_longer_is_not_a_direction(self):
        self.assertNotIn("direction-changed", kinds("The queue is no longer open on Mondays.", "The queue is shorter on Mondays."))

    def test_a_direction_word_after_not_is_left_alone(self):
        before = ("Missed calls were reduced from 40 to 12, but no-shows stayed level. "
                  "The biggest change was the rise in bookings outside office hours.")
        after = ("Missed calls fell from 40 to 12. Out-of-hours bookings went up, "
                 "but the system did not reduce no-shows.")
        self.assertNotIn("direction-changed", kinds(before, after))

    def test_more_delays_called_worse_is_left_alone(self):
        self.assertNotIn("direction-changed", kinds("Rainy days brought increased bus delays in 2024.",
                                                    "Bus delays were worse on rainy days in 2024."))

    def test_an_unrelated_rise_and_fall_is_left_alone(self):
        before = "With increased demand at Christmas, she doubts the plan. Sales dipped by about 4% at first."
        after = "She doubts the plan will survive the Christmas demand. Sales fell by about 4% at first."
        self.assertNotIn("direction-changed", kinds(before, after))


class Tells(unittest.TestCase):
    def test_great_question_in_reported_speech_is_not_a_chatbot_leftover(self):
        for line in ("Great question, said the teacher.", "\"Great question,\" she said.", "“Great question!” he replied."):
            self.assertNotIn("chatbot-leftover", {f["id"] for f in tells.score(line)["found"]}, line)
        self.assertIn("chatbot-leftover", {f["id"] for f in tells.score("Great question! The answer is 4.")["found"]})

    def test_as_an_ai_researcher_is_not_a_chatbot_leftover(self):
        self.assertNotIn("chatbot-leftover", {f["id"] for f in tells.score("As an AI researcher, I study models.")["found"]})
        for line in ("As an AI language model, I cannot browse.", "As an AI, I have no views."):
            self.assertIn("chatbot-leftover", {f["id"] for f in tells.score(line)["found"]}, line)

    def test_a_great_question_to_ask_is_not_a_chatbot_leftover(self):
        self.assertNotIn("chatbot-leftover", {f["id"] for f in tells.score("That is a great question to ask your doctor.")["found"]})
        self.assertIn("chatbot-leftover", {f["id"] for f in tells.score("Great question. The answer is 4.")["found"]})

    def test_certainly_i_would_never_is_not_a_chatbot_leftover(self):
        self.assertNotIn("chatbot-leftover", {f["id"] for f in tells.score("Certainly, I would never do that.")["found"]})
        for line in ("Sure, I can help with that.", "Of course! I will rewrite it.", "Absolutely, I would be happy to help."):
            self.assertIn("chatbot-leftover", {f["id"] for f in tells.score(line)["found"]}, line)

    def test_let_me_know_which_one_you_like_is_not_a_chatbot_leftover(self):
        self.assertNotIn("chatbot-leftover", {f["id"] for f in tells.score("Let me know if you would like the blue one or the red one.")["found"]})
        for line in ("Let me know if you would like me to shorten it.", "Let me know if you’d like any changes."):
            self.assertIn("chatbot-leftover", {f["id"] for f in tells.score(line)["found"]}, line)

    def test_a_citation_after_the_full_stop_names_the_source(self):
        for line in ("Studies show that coffee helps. [1]", "Studies show that coffee helps.[2]"):
            self.assertNotIn("vague-source", {f["id"] for f in tells.score(line)["found"]}, line)
        self.assertIn("vague-source", {f["id"] for f in tells.score("Studies show that coffee helps. Tea [1] is fine.")["found"]})

    def test_overall_counts_as_a_stock_ending_only_in_the_last_paragraph(self):
        found = lambda t: [f["id"] for f in tells.score(t)["found"]]
        self.assertNotIn("stock-ending", found("Overall, sales rose 5%.\n\nCosts fell in the north.\n\nStaff numbers held."))
        self.assertIn("stock-ending", found("Costs fell in the north.\n\nIn conclusion, it was a good year."))
        self.assertIn("stock-ending", found("Costs fell.\n\nOverall, it was a good year.\n"))

    def test_a_cited_claim_is_not_an_unnamed_source(self):
        found = lambda t: [f["id"] for f in tells.score(t)["found"]]
        for cited in ("Studies show the drug works (Smith 2020).", "Research shows it helps [3].",
                      "Experts say it is safe (Lee et al., 2019)."):
            self.assertNotIn("vague-source", found(cited), cited)
        self.assertIn("vague-source", found("Studies show the drug works. Smith (2020) agreed later."))
        self.assertIn("vague-source", found("Experts say it is safe."))

    def test_an_editors_note_in_brackets_is_not_a_placeholder(self):
        found = lambda t: [f["id"] for f in tells.score(t)["found"]]
        for fair in ("[Name withheld] said so.", "The [Date of birth unknown] entry.", "Your [sic] letter came."):
            self.assertNotIn("chatbot-leftover", found(fair), fair)
        for leftover in ("Dear [Name],", "Best, [Your Name]", "Visit [Company Name] today.", "Signed on [Date].",
                         "[Insert link here]", "See [Link to the report].", "Best, [Your Name/Department]"):
            self.assertIn("chatbot-leftover", found(leftover), leftover)

    def test_of_course_i_know_him_is_not_a_chatbot_leftover(self):
        found = lambda t: [f["id"] for f in tells.score(t)["found"]]
        for fair in ("Of course, I know him.", "Absolutely, I agree.", "Sure, I said, fine.", "Certainly, I went."):
            self.assertNotIn("chatbot-leftover", found(fair), fair)
        for leftover in ("Certainly! Here is the plan.", "Sure, I can help with that.", "Absolutely, I'd be happy to help.",
                         "Of course! I will rewrite it."):
            self.assertIn("chatbot-leftover", found(leftover), leftover)

    def test_here_is_the_post_office_is_not_a_chatbot_leftover(self):
        found = lambda t: [f["id"] for f in tells.score(t)["found"]]
        for fair in ("Here is the post office, on the left.", "Here is the email address for the school office.",
                     "Here's the version of events the police gave."):
            self.assertNotIn("chatbot-leftover", found(fair), fair)
        for leftover in ("Here's a polished version of your post:", "Here is the email you asked for:",
                         "Here is your revised email.", "Here is a summary of the article:"):
            self.assertIn("chatbot-leftover", found(leftover), leftover)

    def test_i_hope_this_helps_counts_only_as_a_sign_off(self):
        found = lambda t: [f["id"] for f in tells.score(t)["found"]]
        self.assertIn("chatbot-leftover", found("Here is the plan. I hope this helps!"))
        self.assertIn("chatbot-leftover", found("I hope this helps."))
        self.assertIn("chatbot-leftover", found("I hope this email finds you well. The report is attached."))
        self.assertNotIn("chatbot-leftover", found("I hope this helps my brother with his homework."))
        self.assertNotIn("chatbot-leftover", found("I hope this helps the town recover."))

    def test_clean_text_scores_zero(self):
        self.assertEqual(tells.score("The boiler broke on Monday. We fixed it on Friday.")["points"], 0)

    def test_one_overused_word_is_not_a_sign(self):
        self.assertEqual(tells.score("This is a crucial step.")["found"], [])

    def test_three_overused_words_are(self):
        found = tells.score("A pivotal, vibrant tapestry of crucial ideas.")["found"]
        self.assertEqual([f["id"] for f in found], ["word-cluster"])

    def test_dash_alone_is_not_a_sign(self):
        self.assertEqual(tells.score("It rained — hard — all week.")["found"], [])

    def test_signs(self):
        text = ("Certainly! Here is a draft. The town stands as a testament to resilience, "
                "highlighting its enduring legacy. It's not just a town, it's a community. "
                "Experts say it will thrive.")
        ids = {f["id"] for f in tells.score(text)["found"]}
        self.assertTrue({"chatbot-leftover", "inflated-importance", "trailing-ing",
                         "not-just-but", "vague-source"} <= ids)

    def test_sign_past_its_check_date_is_not_scored(self):
        text = "It's not just a town, it's a community."
        late = tells.score(text, today=datetime.date(2030, 1, 1))
        self.assertEqual(late["points"], 0)
        self.assertIn("not-just-but", late["stale_not_scored"])

    def test_every_sign_has_a_source_and_dates(self):
        for tell in tells.load()["tells"]:
            self.assertTrue(tell["source"].startswith("https://"), tell["id"])
            self.assertLess(datetime.date.fromisoformat(tell["added"]),
                            datetime.date.fromisoformat(tell["review_by"]), tell["id"])
            self.assertIn(tell["evidence"], {"certain", "measured", "catalogue"})


class Plain(unittest.TestCase):
    def test_words_per_sentence_counts_short_sentences_too(self):
        from ownwords import plain
        self.assertEqual(plain.measure("Ana came to the big town today. Bo left.")["words_per_sentence"], 4.5)
        self.assertEqual(plain.measure("Ana came. Bo left.")["words_per_sentence"], 2.0)
        self.assertEqual(plain.measure("Ana came. Bo left.")["longest_sentence"], 2)
        self.assertEqual(plain.measure("")["words_per_sentence"], 0.0)

    HEAVY = ("In order to facilitate the implementation of the new system, the team conducted an "
             "analysis of the requirements prior to the commencement of work.")
    LIGHT = "The team studied what the new system needed before they started work."

    def test_heavy_words_are_found_with_a_plainer_word(self):
        found = {h["text"].lower(): h["plainer"] for h in plain.measure(self.HEAVY)["heavy_words"]}
        self.assertEqual(found["in order to"], "to")
        self.assertEqual(found["prior to"], "before")
        self.assertIn("facilitate", found)

    def test_hidden_verbs_are_found(self):
        phrases = [p["text"].lower() for p in plain.measure(self.HEAVY)["noun_heavy_phrases"]]
        self.assertIn("conducted an analysis", phrases)

    def test_plain_text_is_clean(self):
        m = plain.measure(self.LIGHT)
        self.assertEqual(m["heavy_words"] + m["noun_heavy_phrases"], [])

    def test_compare_says_plainer(self):
        notes = plain.compare(self.HEAVY, self.LIGHT)
        self.assertTrue(notes and all(n.startswith("plainer") for n in notes), notes)
        self.assertTrue(all(n.startswith("heavier") for n in plain.compare(self.LIGHT, self.HEAVY)))

    def test_quotations_are_not_judged(self):
        self.assertEqual(plain.measure('She said "we will utilize it in order to win".')["heavy_words"], [])

    def test_no_plainer_word_changes_how_sure_a_claim_is(self):
        for heavy, simple in plain.HEAVY.items():
            before, after = f"The team will {heavy} it.", f"The team will {simple} it."
            findings = [f for f in claims.compare(before, after) if f["level"] == "fail"]
            self.assertEqual(findings, [], (heavy, simple))


class ReadingGrade(unittest.TestCase):
    def test_simple_text_scores_lower_than_heavy_text(self):
        simple = plain.measure("The cat sat on the mat. It was a big cat. We like it.")["reading_grade"]
        heavy = plain.measure("The implementation of comprehensive organisational methodologies necessitates "
                              "considerable deliberation regarding institutional accountability.")["reading_grade"]
        self.assertLess(simple, 3)
        self.assertGreater(heavy, 16)

    def test_empty_text_is_zero(self):
        self.assertEqual(plain.measure("")["reading_grade"], 0.0)


class Quirks(unittest.TestCase):
    TEXT = ("However, the pilot ran from 3 March 2025 across 12 clinics, and it's fair to say "
            "the staff liked it. Dr. Amara Osei said the results \"suggest that the effect is real\" "
            "and that waits may fall by about 15%. I think the team did well because the plan was "
            "simple. See https://example.org/the-report for the full story.")

    def test_slips_are_added_and_listed(self):
        changed, notes = quirks.add(self.TEXT, seed=1, every=20)
        self.assertNotEqual(changed, self.TEXT)
        self.assertGreaterEqual(len(notes), 2)

    def test_one_common_word_is_not_misspelled_every_time(self):
        text = "We went to the shop and the park and the pool with the dog because the sun was out. " * 6
        _, notes = quirks.add(text, seed=4, every=10)
        spelled = [n for n in notes if "spelled" in n]
        self.assertLessEqual(sum('"the"' in n for n in spelled), 1)

    def test_same_seed_same_result(self):
        self.assertEqual(quirks.add(self.TEXT, seed=3), quirks.add(self.TEXT, seed=3))

    def test_facts_and_claims_survive_every_seed(self):
        for seed in range(40):
            changed, _ = quirks.add(self.TEXT, seed=seed, every=10)
            self.assertEqual(check(self.TEXT, changed)["verdict"], "pass", (seed, changed))
            for kept in ("3 March 2025", "12 clinics", "Dr. Amara Osei", "about 15%", "may fall",
                         "\"suggest that the effect is real\"", "https://example.org/the-report"):
                self.assertIn(kept, changed, seed)

    def test_each_kind_can_be_asked_for_alone(self):
        text = self.TEXT + (" The staff liked it a lot, but they're not sure it would have worked in winter. "
                            "The plan was simple, and the team did well.")
        words = {"spelling": ("spelled",), "grammar": ("written as", "typed twice", "no capital", "small"),
                 "punctuation": ("comma", "apostrophe", "full stop"), "spacing": ("space",)}
        for kind, marks in words.items():
            changed, notes = quirks.add(text, seed=2, every=15, kinds=[kind])
            self.assertTrue(notes, kind)
            for note in notes:
                self.assertTrue(any(mark in note for mark in marks), (kind, note))
            self.assertEqual(check(text, changed)["verdict"], "pass", kind)

    def test_spacing_slips_change_nothing_but_spaces(self):
        changed, notes = quirks.add(self.TEXT, seed=5, every=10, kinds=["spacing"])
        self.assertTrue(notes)
        self.assertEqual(changed.replace(" ", ""), self.TEXT.replace(" ", ""))

    def test_an_unknown_kind_adds_nothing(self):
        self.assertEqual(quirks.add(self.TEXT, kinds=["nonsense"]), (self.TEXT, []))

    def test_real_rewrites_still_pass_the_lock(self):
        for path in sorted((ROOT / "evals" / "trial" / "with").glob("[0-9]*.txt")):
            if path.name.endswith(".original.txt"):
                continue
            text = path.read_text(encoding="utf-8")
            for seed in range(5):
                changed, _ = quirks.add(text, seed=seed, every=40)
                self.assertEqual(check(text, changed)["verdict"], "pass", (path.name, seed))


class Regressions(unittest.TestCase):
    def test_every_past_failure(self):
        cases = json.loads((ROOT / "evals" / "regressions" / "cases.json").read_text())
        self.assertGreaterEqual(len(cases), 10)
        for case in cases:
            with self.subTest(case["name"]):
                result = check(case["before"], case["after"])
                if case["expect"] == "pass":
                    self.assertEqual(result["verdict"], "pass", result)
                elif case["expect"] == "review":
                    self.assertEqual(result["verdict"], "review", result)
                    found = {f["kind"] for f in result["review"]}
                    self.assertTrue(set(case["kinds"]) <= found, found)
                else:
                    self.assertEqual(result["verdict"], "fail", result)
                    found = {f["kind"] for f in result["fail"]}
                    self.assertTrue(set(case["kinds"]) <= found, found)


class CommandLine(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run([sys.executable, str(ROOT / "scripts" / "ownwords"), *args],
                              capture_output=True, text=True)

    def setUp(self):
        import tempfile
        self.dir = Path(tempfile.mkdtemp())
        (self.dir / "a.txt").write_text("It is not just a tool, but a platform used by 40 teams.")
        (self.dir / "good.txt").write_text("It is a tool and a platform used by 40 teams.")
        (self.dir / "bad.txt").write_text("It is a platform used by 50 teams.")
        (self.dir / "empty.txt").write_text("")

    def feed(self, text, *args):
        return subprocess.run([sys.executable, str(ROOT / "scripts" / "ownwords"), *args],
                              capture_output=True, text=True, input=text)

    def test_a_missing_file_is_named_in_plain_words(self):
        for args in (("check", str(self.dir / "a.txt"), str(self.dir / "nope.txt")), ("score", str(self.dir / "nope.txt")),
                     ("kept", str(self.dir / "a.txt"), str(self.dir / "nope.txt"))):
            out = self.run_cli(*args)
            self.assertEqual(out.returncode, 2, args)
            self.assertIn("nope.txt: there is no such file", out.stderr, args)
            self.assertNotIn("Errno", out.stderr, args)

    def test_an_empty_rewrite_fails(self):
        self.assertIn("text-gone", kinds("Hello there, team.", ""))
        self.assertIn("text-gone", kinds("Hello there, team.", "  \n "))
        self.assertEqual(kinds("", ""), set())
        out = self.run_cli("check", str(self.dir / "a.txt"), str(self.dir / "empty.txt"))
        self.assertEqual(out.returncode, 1)
        self.assertIn("The rewrite is empty", out.stdout)

    def test_scoring_an_empty_file_says_there_is_nothing_to_score(self):
        out = self.run_cli("score", str(self.dir / "empty.txt"))
        self.assertEqual(out.returncode, 0)
        self.assertIn("no text to score", out.stdout)
        self.assertNotIn("Reading level", out.stdout)

    def test_a_byte_order_mark_is_not_text(self):
        (self.dir / "bom.txt").write_bytes("\ufeffIt is a tool and a platform used by 40 teams.".encode("utf-8"))
        out = self.run_cli("check", str(self.dir / "bom.txt"), str(self.dir / "good.txt"), "--diff")
        self.assertIn("PASS", out.stdout)
        self.assertNotIn("[-", out.stdout.split("word by word", 1)[-1].split("\n", 1)[-1])
        self.assertNotIn("\ufeff", out.stdout)
        for side in ("x", "y"):
            (self.dir / side).mkdir()
        (self.dir / "x" / "one.txt").write_bytes("\ufeffAna came.".encode("utf-8"))
        (self.dir / "y" / "one.txt").write_text("Ana came.")
        self.assertEqual(self.run_cli("check", str(self.dir / "x"), str(self.dir / "y"), "--quiet").stdout.strip(), "PASS")

    def test_a_folder_check_names_originals_with_no_rewrite(self):
        for side in ("x", "y"):
            (self.dir / side).mkdir()
        (self.dir / "x" / "one.txt").write_text("Ana came.")
        (self.dir / "y" / "one.txt").write_text("Ana came.")
        (self.dir / "x" / "two.txt").write_text("Bo came.")
        out = self.run_cli("check", str(self.dir / "x"), str(self.dir / "y"))
        self.assertIn("two.txt", out.stdout)
        self.assertIn("has no rewrite", out.stdout)

    def test_waive_with_no_kind_shows_the_form_to_use(self):
        out = self.run_cli("check", str(self.dir / "a.txt"), str(self.dir / "good.txt"), "--waive", "=because")
        self.assertEqual(out.returncode, 2)
        self.assertIn("--waive needs a kind before the =", out.stderr)
        self.assertIn("KIND=reason", out.stderr)
        out = self.run_cli("check", str(self.dir / "a.txt"), str(self.dir / "good.txt"), "--waive", "number-lost")
        self.assertIn("KIND=reason", out.stderr)

    def test_a_port_out_of_range_is_refused_plainly(self):
        for port in ("99999", "-1"):
            out = self.run_cli("web", "--port", port)
            self.assertEqual(out.returncode, 2, port)
            self.assertIn("--port must be a number from 0 to 65535", out.stderr)
            self.assertNotIn("Traceback", out.stderr)

    def test_fail_over_must_be_a_real_number(self):
        for bad in ("nan", "inf", "-1"):
            out = self.run_cli("score", str(self.dir / "a.txt"), "--fail-over", bad)
            self.assertEqual(out.returncode, 2, bad)
            self.assertIn("--fail-over must be a number of points, 0 or more", out.stderr)
        self.assertEqual(self.run_cli("score", str(self.dir / "good.txt"), "--fail-over", "0").returncode, 0)

    def test_quirks_every_must_be_at_least_one_word(self):
        for bad in ("0", "-5"):
            out = self.run_cli("quirks", str(self.dir / "a.txt"), "--every", bad)
            self.assertEqual(out.returncode, 2, bad)
            self.assertIn("--every must be a whole number of words, 1 or more", out.stderr)

    def test_quirks_kinds_given_empty_is_refused(self):
        for bad in ("", ",", " , "):
            out = self.run_cli("quirks", str(self.dir / "a.txt"), "--kinds", bad)
            self.assertEqual(out.returncode, 2, repr(bad))
            self.assertIn("--kinds needs at least one kind", out.stderr)
        self.assertEqual(self.run_cli("quirks", str(self.dir / "a.txt")).returncode, 0)

    def test_quirks_output_ends_its_line_on_a_screen_only(self):
        import io
        from ownwords import cli

        class Screen(io.StringIO):
            def isatty(self):
                return True
        screen, pipe = Screen(), io.StringIO()
        cli._show("It is done.", screen)
        cli._show("It is done.", pipe)
        self.assertEqual(screen.getvalue(), "It is done.\n")
        self.assertEqual(pipe.getvalue(), "It is done.")
        screen = Screen()
        cli._show("It is done.\n", screen)
        self.assertEqual(screen.getvalue(), "It is done.\n")

    def test_an_original_piped_in_is_used_for_the_report_and_the_word_diff_too(self):
        page = self.dir / "r.html"
        original = (self.dir / "a.txt").read_text()
        out = self.feed(original, "check", "-", str(self.dir / "good.txt"), "--diff", "--html", str(page))
        self.assertIn("[-not just-]", out.stdout)
        self.assertIn("not just a tool", page.read_text())

    def test_both_texts_cannot_come_from_the_keyboard(self):
        out = self.feed("same", "check", "-", "-")
        self.assertEqual(out.returncode, 2)
        self.assertIn("Only one of the two texts can be read from -", out.stderr)

    def test_waive_refuses_a_kind_that_does_not_exist(self):
        out = self.run_cli("check", str(self.dir / "a.txt"), str(self.dir / "bad.txt"), "--waive", "number-lsot=agreed with client")
        self.assertEqual(out.returncode, 2)
        self.assertIn("--waive: number-lsot is not a kind of finding. Did you mean number-lost?", out.stderr)

    def test_html_is_saved_with_quiet_or_json_too(self):
        for flag in ("--quiet", "--json"):
            page = self.dir / f"r{flag}.html"
            self.run_cli("check", str(self.dir / "a.txt"), str(self.dir / "good.txt"), flag, "--html", str(page))
            self.assertTrue(page.exists(), flag)
        ex = ROOT / "examples" / "folder"
        folder = self.dir / "pages"
        self.run_cli("check", "--quiet", str(ex / "originals"), str(ex / "rewrites"), "--html", str(folder))
        self.assertTrue((folder / "index.html").exists())

    def test_a_file_that_is_not_utf8_text_is_a_plain_message(self):
        odd = self.dir / "latin1.txt"
        odd.write_bytes("Caf\xe9 for 40 teams.".encode("latin-1"))
        for args in (("check", str(odd), str(self.dir / "good.txt")), ("score", str(odd))):
            out = self.run_cli(*args)
            self.assertEqual(out.returncode, 2, args[0])
            self.assertIn(f"{odd} is not UTF-8 text", out.stderr)
            self.assertNotIn("Traceback", out.stderr)

    def test_result_files_that_cannot_be_saved_are_a_plain_message(self):
        nowhere = self.dir / "no-such-folder" / "out"
        a, good = str(self.dir / "a.txt"), str(self.dir / "good.txt")
        for args in (("check", a, good, "--html", str(nowhere)), ("quirks", a, "-o", str(nowhere))):
            out = self.run_cli(*args)
            self.assertEqual(out.returncode, 2, args[0])
            self.assertIn(f"Could not save {nowhere}", out.stderr)
            self.assertNotIn("Traceback", out.stderr)

    def test_every_check_option_is_explained_somewhere(self):
        import re
        docs = "".join(f.read_text() for f in [ROOT / "README.md", ROOT / "scripts" / "README.md", *(ROOT / "docs").glob("*.md")])
        options = set(re.findall(r"--[a-z][a-z-]+", self.run_cli("check", "--help").stdout)) - {"--help"}
        self.assertTrue(options)
        self.assertEqual(sorted(o for o in options if o not in docs), [])

    def test_folder_example_gives_one_of_each(self):
        ex = ROOT / "examples" / "folder"
        out = self.run_cli("check", str(ex / "originals"), str(ex / "rewrites"))
        self.assertEqual(out.returncode, 1)
        verdicts = {line.split()[0]: line.split()[1] for line in out.stdout.splitlines()[:3]}
        self.assertEqual(verdicts, {"budget.txt": "FAIL", "clinic.txt": "PASS", "survey.txt": "REVIEW"})
        self.assertFalse(any(line != line.rstrip() for line in out.stdout.splitlines()))
        quiet = self.run_cli("check", "--quiet", str(ex / "originals"), str(ex / "rewrites"))
        self.assertEqual((quiet.stdout, quiet.returncode), ("FAIL\n", 1))

    def test_exit_codes(self):
        a, good, bad = (str(self.dir / n) for n in ("a.txt", "good.txt", "bad.txt"))
        self.assertEqual(self.run_cli("check", a, good).returncode, 0)
        self.assertEqual(self.run_cli("check", a, bad).returncode, 1)
        self.assertEqual(self.run_cli("check", a, str(self.dir / "missing.txt")).returncode, 2)

    def test_waiver_needs_a_reason_and_is_shown(self):
        a, bad = str(self.dir / "a.txt"), str(self.dir / "bad.txt")
        self.assertEqual(self.run_cli("check", a, bad, "--waive", "number-lost=").returncode, 2)
        done = self.run_cli("check", a, bad, "--waive", "number-lost=typo in source",
                            "--waive", "number-added=typo in source")
        self.assertIn("reason given: typo in source", done.stdout)

    def test_score_fail_over(self):
        a = str(self.dir / "a.txt")
        self.assertEqual(self.run_cli("score", a).returncode, 0)
        self.assertEqual(self.run_cli("score", a, "--fail-over", "5").returncode, 1)

    def test_kept_records_what_the_person_changed(self):
        (self.dir / "final.txt").write_text("It is a tool used by 40 teams.")
        log = self.dir / "log" / "kept.jsonl"
        done = self.run_cli("kept", str(self.dir / "good.txt"), str(self.dir / "final.txt"), "--log", str(log))
        self.assertEqual(done.returncode, 0)
        record = json.loads(log.read_text().splitlines()[0])
        self.assertEqual(record["sentences_changed"], 1)
        self.assertEqual(record["added"], ["It is a tool used by 40 teams."])

    def test_version_matches_the_project_file(self):
        done = self.run_cli("--version")
        self.assertEqual(done.returncode, 0)
        self.assertIn(f'version = "{done.stdout.strip()}"', (ROOT / "pyproject.toml").read_text())

    def test_a_folder_of_rewrites_is_checked_file_by_file(self):
        originals, rewrites = self.dir / "originals", self.dir / "rewrites"
        originals.mkdir(); rewrites.mkdir()
        (originals / "a.txt").write_text("It ran in 12 clinics.\n")
        (rewrites / "a.txt").write_text("It ran in twelve clinics.\n")
        (originals / "b.txt").write_text("It cost about $3 million.\n")
        (rewrites / "b.txt").write_text("It cost $4 million.\n")
        (rewrites / "c.txt").write_text("No original for this one.\n")
        done = self.run_cli("check", str(originals), str(rewrites))
        self.assertEqual(done.returncode, 1)
        self.assertIn("2 checked: 1 passed, 0 to look at, 1 failed.", done.stdout)
        self.assertIn("Not checked", done.stdout)
        self.assertIn("c.txt", done.stdout)
        as_json = json.loads(self.run_cli("check", str(originals), str(rewrites), "--json").stdout)
        self.assertEqual({k: v["verdict"] for k, v in as_json.items()}, {"a.txt": "pass", "b.txt": "fail"})

    def test_diff_marks_cut_and_added_words(self):
        from ownwords.cli import word_changes
        self.assertEqual(word_changes("It is important to note that costs rose.", "Costs rose."),
                         "[-It is important to note that costs-] {+Costs+} rose.")
        self.assertEqual(word_changes("Same text here.", "Same text here."), "Same text here.")
        self.assertEqual(word_changes("The very big cat sat.", "The cat sat."), "The [-very big-] cat sat.")
        self.assertEqual(word_changes("The cat sat.", "The big cat sat."), "The {+big+} cat sat.")
        (self.dir / "b.txt").write_text("The pilot ran in 12 clinics.\n")
        (self.dir / "a.txt").write_text("The pilot ran in twelve clinics.\n")
        done = self.run_cli("check", str(self.dir / "b.txt"), str(self.dir / "a.txt"), "--diff")
        self.assertIn("[-12-] {+twelve+}", done.stdout)

    def test_html_report_loads_nothing_and_runs_nothing(self):
        from ownwords import report
        from ownwords.cli import PLAIN, check as run
        page = report.page("It cost $3.", "It cost $4.", run("It cost $3.", "It cost $4."), PLAIN)
        self.assertIn("default-src 'none'", page)
        self.assertNotIn("<script", page)
        self.assertNotIn("http", page.split("<main>")[0].replace("http-equiv", ""))

    def test_html_report_is_saved_and_escapes_the_text(self):
        (self.dir / "b.txt").write_text('The pilot ran in 12 clinics. <script>alert(1)</script>\n')
        (self.dir / "a.txt").write_text('The pilot ran in 14 clinics. <script>alert(1)</script>\n')
        out = self.dir / "report.html"
        done = self.run_cli("check", str(self.dir / "b.txt"), str(self.dir / "a.txt"), "--html", str(out))
        self.assertEqual(done.returncode, 1)
        page = out.read_text()
        self.assertIn("Failed.", page)
        self.assertIn("A number is missing: 12", page)
        self.assertIn("<del>12</del>", page)
        self.assertNotIn("<script>", page)
        self.assertIn("&lt;script&gt;", page)
        from ownwords import report
        self.assertEqual(report._changes("The pilot ran in 12 clinics.", "The pilot ran across 12 clinics."),
                         "The pilot ran <del>in</del> <ins>across</ins> 12 clinics.")

    def test_a_folder_check_saves_one_report_per_file_and_an_index(self):
        originals, rewrites, reports = self.dir / "o", self.dir / "r", self.dir / "reports"
        originals.mkdir(); rewrites.mkdir()
        (originals / "a.txt").write_text("It ran in 12 clinics.\n")
        (rewrites / "a.txt").write_text("It ran in 14 clinics.\n")
        (originals / "b.md").write_text("It may help.\n")
        (rewrites / "b.md").write_text("It may help.\n")
        done = self.run_cli("check", str(originals), str(rewrites), "--html", str(reports))
        self.assertEqual(done.returncode, 1)
        self.assertEqual(sorted(p.name for p in reports.iterdir()), ["a.html", "b.html", "index.html"])
        front = (reports / "index.html").read_text()
        self.assertIn('href="a.html"', front)
        self.assertIn("1 passed, 0 to look at, 1 failed.", front)
        self.assertIn("<del>12</del>", (reports / "a.html").read_text())

    def test_words_to_keep_can_come_from_a_file(self):
        (self.dir / "b.txt").write_text("The Fennel 3 front light is bright.\n")
        (self.dir / "a.txt").write_text("The Fennel 3 lamp is bright.\n")
        (self.dir / "keep.txt").write_text("# product words\nfront light\n\n")
        done = self.run_cli("check", str(self.dir / "b.txt"), str(self.dir / "a.txt"),
                            "--keep-file", str(self.dir / "keep.txt"))
        self.assertEqual(done.returncode, 1)
        self.assertIn("front light", done.stdout)
        self.assertEqual(self.run_cli("check", str(self.dir / "b.txt"), str(self.dir / "a.txt"),
                                      "--keep-file", str(self.dir / "missing.txt")).returncode, 2)

    def test_quiet_prints_only_the_verdict(self):
        (self.dir / "b.txt").write_text("It cost $3 million.\n")
        (self.dir / "a.txt").write_text("It cost $4 million.\n")
        done = self.run_cli("check", str(self.dir / "b.txt"), str(self.dir / "a.txt"), "--quiet")
        self.assertEqual((done.returncode, done.stdout), (1, "FAIL\n"))

    def test_score_takes_a_folder(self):
        (self.dir / "drafts").mkdir()
        (self.dir / "drafts" / "one.txt").write_text("It is important to note that we delve into this.\n")
        (self.dir / "drafts" / "two.md").write_text("We met on Tuesday.\n")
        (self.dir / "drafts" / "skip.json").write_text("{}\n")
        done = self.run_cli("score", str(self.dir / "drafts"), "--json")
        self.assertEqual(done.returncode, 0)
        self.assertEqual(sorted(Path(k).name for k in json.loads(done.stdout)), ["one.txt", "two.md"])

    def test_a_folder_and_a_file_together_is_refused(self):
        (self.dir / "only").mkdir()
        (self.dir / "x.txt").write_text("Hello there.\n")
        self.assertEqual(self.run_cli("check", str(self.dir / "only"), str(self.dir / "x.txt")).returncode, 2)

    def test_a_fact_in_the_wrong_place_gets_its_own_headline(self):
        (self.dir / "b.txt").write_text("It ran in 12 clinics with 40 staff.\n")
        (self.dir / "a.txt").write_text("It ran in 40 clinics with 12 staff.\n")
        done = self.run_cli("check", str(self.dir / "b.txt"), str(self.dir / "a.txt"))
        self.assertEqual(done.returncode, 3)
        self.assertIn("one may be in the wrong place", done.stdout)
        added = self.run_cli("check", str(ROOT / "examples" / "before.txt"), str(ROOT / "examples" / "added-claim.txt"))
        self.assertIn("no facts changed", added.stdout)

    def test_examples_do_what_their_readme_says(self):
        before = str(ROOT / "examples" / "before.txt")
        self.assertEqual(self.run_cli("check", before, str(ROOT / "examples" / "good-rewrite.txt")).returncode, 0)
        self.assertEqual(self.run_cli("check", before, str(ROOT / "examples" / "bad-rewrite.txt")).returncode, 1)
        added = self.run_cli("check", before, str(ROOT / "examples" / "added-claim.txt"))
        self.assertEqual(added.returncode, 3)
        self.assertIn("Staff found the new system encouraging", added.stdout)

    def test_quirks_takes_a_list_of_kinds(self):
        a = str(self.dir / "a.txt")
        self.assertEqual(self.run_cli("quirks", a, "--kinds", "spacing,grammar").returncode, 0)
        self.assertEqual(self.run_cli("quirks", a, "--kinds", "nonsense").returncode, 2)

    def test_keep_fails_when_the_word_is_gone(self):
        a = self.dir / "keep-a.txt"; b = self.dir / "keep-b.txt"
        a.write_text("The front light is bright."); b.write_text("The light is bright.")
        self.assertEqual(self.run_cli("check", str(a), str(b)).returncode in (0, 3), True)
        done = self.run_cli("check", str(a), str(b), "--keep", "front light")
        self.assertEqual(done.returncode, 1)
        self.assertIn("kept-word-lost", done.stdout)

    def test_json(self):
        a, bad = str(self.dir / "a.txt"), str(self.dir / "bad.txt")
        self.assertEqual(json.loads(self.run_cli("check", a, bad, "--json").stdout)["verdict"], "fail")
        self.assertIn("do_not_enforce", json.loads(self.run_cli("tells", "--json").stdout))


class Moved(unittest.TestCase):
    def test_a_changed_name_at_the_start_of_a_sentence(self):
        from ownwords import moved
        self.assertEqual(moved.openers_changed("Acme paid the fine.", "Bolt paid the fine."), ["Acme before, Bolt after"])
        self.assertIn("opener-changed", kinds("Acme paid the fine.", "Bolt paid the fine."))
        self.assertEqual(moved.openers_changed("Let’s meet at noon today.", "Let's meet at noon today."), [])
        self.assertEqual(moved.openers_changed("However the team paid the fine.", "Still the team paid the fine."), [])

    def test_a_two_letter_name_swap(self):
        from ownwords import moved
        self.assertEqual(moved.names_swapped("Ana thanked Bo.", "Bo thanked Ana."), ["Ana and Bo"])
        self.assertEqual(moved.names_swapped("Dr Osei thanked Bo.", "Dr Osei thanked Bo warmly."), [])

    """Facts that are still on the page but no longer in the right place."""

    def test_a_date_that_lost_its_year_is_pointed_at(self):
        result = check("The trial ran from 3 March 2025 to June 2025 with 40 people.",
                       "The trial ran from March 3 to June 2025 with 40 people.")
        self.assertEqual(result["verdict"], "review")
        self.assertEqual([f["kind"] for f in result["review"]], ["date-reshaped"])
        self.assertIn("2025", result["review"][0]["detail"])

    def test_a_date_written_another_way_is_left_alone(self):
        for after in ("From March 3, 2025 until June 2025, the trial ran with 40 people.",
                      "The trial ran from the 3rd of March 2025 to June 2025 with 40 people."):
            self.assertEqual(kinds("The trial ran from 3 March 2025 to June 2025 with 40 people.", after), set())

    def test_a_range_of_days_is_left_alone(self):
        self.assertEqual(kinds("The festival runs from June 12th to 14th, 2026.",
                               "The festival runs 12 to 14 June 2026."), set())

    def test_a_year_that_is_gone_is_reported_once_as_missing(self):
        got = kinds("The update is dated October 26, 2023.", "The update is dated October 26.")
        self.assertIn("number-lost", got)
        self.assertNotIn("date-reshaped", got)


    def test_may_is_a_month_only_with_a_day_or_year(self):
        from ownwords import moved
        self.assertEqual(moved.dates_reshaped("It opens on 5 May 2026 and closes in June 2026.",
                                              "It opens on May 5 and closes in June 2026."),
                         ["May had the year 2026 beside it"])
        self.assertEqual(moved.dates_reshaped("Costs may rise by 5 points in 2026.",
                                              "In 2026 costs may go up 5 points."), [])

    def test_two_numbers_that_changed_places_are_pointed_at(self):
        result = check("It ran in 12 clinics with 40 staff.", "It ran in 40 clinics with 12 staff.")
        self.assertEqual(result["verdict"], "review")
        self.assertEqual([(f["kind"], f["detail"]) for f in result["review"]], [("numbers-swapped", "12 and 40")])

    def test_a_swap_is_seen_when_a_number_has_a_word_on_one_side_only(self):
        self.assertIn("numbers-swapped", kinds("She married in 1835. By the time she died it was 1852.",
                                               "She married in 1852. By the time she died it was 1835."))

    def test_a_swap_is_seen_when_one_number_appears_twice(self):
        before = "The 2026 plan covers 9 sites. Work starts in spring. The 2026 budget is fixed."
        after = "The 9 plan covers 2026 sites. Work starts in spring. The 2026 budget is fixed."
        self.assertIn("numbers-swapped", kinds(before, after))

    def test_numbers_moved_with_their_words_are_left_alone(self):
        self.assertEqual(kinds("It ran in 12 clinics with 40 staff.", "With 40 staff, it ran in 12 clinics."), set())
        self.assertEqual(kinds("It ran in 12 clinics with 40 staff.", "Forty staff ran it in twelve clinics."), set())


    def test_two_names_that_changed_places_are_pointed_at(self):
        result = check("Lena approved the budget. Tariq raised the delay.",
                       "Tariq approved the budget. Lena raised the delay.")
        self.assertEqual(result["verdict"], "review")
        self.assertEqual([(f["kind"], f["detail"]) for f in result["review"]], [("names-swapped", "Lena and Tariq")])

    def test_names_moved_with_their_words_are_left_alone(self):
        before = "Lena approved the budget. Tariq raised the delay."
        self.assertEqual(kinds(before, "Tariq raised the delay. Lena approved the budget."), set())
        self.assertEqual(kinds("Lena and Tariq met in Leeds.", "Tariq and Lena met in Leeds."), set())


    def test_a_changed_unit_is_pointed_at(self):
        result = check("The pilot ran for 12 weeks in 3 clinics.", "The pilot ran for 12 months in 3 clinics.")
        self.assertEqual(result["verdict"], "review")
        self.assertEqual([(f["kind"], f["detail"]) for f in result["review"]],
                         [("unit-changed", "12 weeks before, 12 months after")])

    def test_mi_and_l_are_units(self):
        self.assertIn("unit-changed", kinds("The farm is 5 km away.", "The farm is 5 mi away."))
        self.assertIn("unit-changed", kinds("Add 5 ml of oil.", "Add 5 l of oil."))
        self.assertIn("unit-changed", kinds("Add 2 L of water.", "Add 2 ml of water."))
        self.assertEqual(kinds("The farm is 5 mi away.", "The farm is 5 miles away."), set())

    def test_the_same_unit_written_another_way_is_left_alone(self):
        self.assertEqual(kinds("The 12-week pilot covered 40 km of road.",
                               "The pilot ran for 12 weeks and covered 40 kilometres of road."), set())

    def test_an_exact_conversion_is_a_point_to_review_not_a_failure(self):
        for before, after in (("The call lasted 90 minutes.", "The call lasted 1.5 hours."),
                              ("The route is 2,500 metres long.", "The route is 2.5 km long."),
                              ("It weighs 1.2 kg.", "It weighs 1,200 grams.")):
            with self.subTest(after):
                result = check(before, after)
                self.assertEqual((result["verdict"], [f["kind"] for f in result["review"]]),
                                 ("review", ["unit-converted"]))

    def test_a_mile_is_never_treated_as_a_round_number_of_km(self):
        self.assertIn("number-lost", kinds("The route is 5 miles long.", "The route is 8 km long."))

    def test_the_page_explains_a_conversion_in_plain_words(self):
        from ownwords import web
        data = web.checked("The call lasted 90 minutes.", "The call lasted 1.5 hours.")
        self.assertEqual(data["verdict"], "review")
        self.assertIn("check the sum", data["findings"][0]["plain"])

    def test_a_wrong_conversion_still_fails(self):
        self.assertIn("number-lost", kinds("The call lasted 90 minutes.", "The call lasted 2 hours."))

    def test_months_are_not_converted_into_days(self):
        self.assertIn("number-lost", kinds("It took 3 months.", "It took 90 days."))

    def test_a_quotation_given_to_another_person_is_pointed_at(self):
        before = 'Lena Fischer chaired the meeting. Tariq Aziz said the launch "will slip by a week".'
        after = 'Tariq Aziz was at the meeting. Lena Fischer, who chaired it, said the launch "will slip by a week".'
        result = check(before, after)
        self.assertEqual(result["verdict"], "review")
        self.assertIn(("speaker-changed", "Aziz before, Fischer after"),
                      [(f["kind"], f["detail"]) for f in result["review"]])

    def test_a_quotation_kept_with_its_speaker_is_left_alone(self):
        before = 'Lena Fischer chaired the meeting. Tariq Aziz said the launch "will slip by a week".'
        after = 'The launch "will slip by a week", Tariq Aziz said. Lena Fischer chaired the meeting.'
        self.assertEqual(kinds(before, after), set())


class Docs(unittest.TestCase):
    def test_every_kind_of_finding_has_a_plain_label(self):
        import re
        from ownwords.cli import PLAIN
        found = set()
        for source in (ROOT / "ownwords").glob("*.py"):
            found |= set(re.findall(r'"kind":\s*"([a-z-]+)"', source.read_text()))
        found |= {f"{k}-{way}" for k in ("number", "date", "time", "link", "email", "citation", "quote")
                  for way in ("lost", "added")}
        self.assertGreater(len(found), 20)
        self.assertEqual(sorted(k for k in found if k not in PLAIN), [])

    def test_every_link_between_pages_leads_somewhere(self):
        import re
        pages = [p for p in ROOT.rglob("*.md") if ".git" not in p.parts and "evals" not in p.parts]
        self.assertGreater(len(pages), 5)
        broken = []
        for page in pages:
            for target in re.findall(r"\]\(([^)\s]+)\)", page.read_text(encoding="utf-8")):
                if target.startswith(("http://", "https://", "mailto:", "#")):
                    continue
                if not (page.parent / target.split("#")[0]).exists():
                    broken.append(f"{page.relative_to(ROOT)} -> {target}")
        self.assertEqual(broken, [])


class PageGuide(unittest.TestCase):
    def test_the_guide_names_the_real_settings(self):
        from ownwords import web
        guide = (ROOT / "docs" / "PAGE.md").read_text()
        helped = subprocess.run([sys.executable, str(ROOT / "scripts" / "ownwords"), "web", "--help"],
                                capture_output=True, text=True).stdout
        for flag in ("--port", "--model", "--ollama"):
            self.assertIn(flag, guide)
            self.assertIn(flag, helped)
        self.assertIn("8787", guide)
        self.assertIn(f"{web.MOST_CHARACTERS:,} characters", guide)


class TrialReport(unittest.TestCase):
    def test_trial_check_counts_every_saved_rewrite(self):
        out = subprocess.run([sys.executable, str(ROOT / "scripts" / "trial_check.py")], capture_output=True, text=True)
        self.assertEqual(out.returncode, 0)
        self.assertRegex(out.stdout, r"\nwith\s+\d+\s+\d+\s+0\n")   # no skill rewrite fails
        listed = subprocess.run([sys.executable, str(ROOT / "scripts" / "trial_check.py"), "--list"],
                                capture_output=True, text=True).stdout.splitlines()
        self.assertGreaterEqual(len(listed), 100)

    def test_the_report_finds_the_repeat_runs(self):
        done = subprocess.run([sys.executable, str(ROOT / "scripts" / "trial_report.py")],
                              capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("with-2026-12-03 the skill: 8 rewrites", done.stdout)
        self.assertIn("with-2026-12-03-rerun the skill: 8 rewrites", done.stdout)

    def test_the_skill_rerun_changed_no_fact(self):
        for original in sorted((ROOT / "evals" / "trial" / "with").glob("*.original.txt")):
            if original.name[:2] < "09":
                continue
            rewrite = ROOT / "evals" / "trial" / "with-2026-12-03-rerun" / original.name.replace(".original", "")
            with self.subTest(rewrite.name):
                self.assertEqual(check(original.read_text(), rewrite.read_text())["fail"], [])


class Versions(unittest.TestCase):
    def test_the_version_is_the_same_everywhere(self):
        import re
        import ownwords
        package = re.search(r'^version = "([^"]+)"', (ROOT / "pyproject.toml").read_text(), re.M).group(1)
        cited = re.search(r"^version: (\S+)", (ROOT / "CITATION.cff").read_text(), re.M).group(1)
        self.assertEqual({package, cited}, {ownwords.__version__})


class Added(unittest.TestCase):
    def test_dotted_short_form_does_not_end_a_sentence(self):
        from ownwords import added
        self.assertEqual(added.new_sentences("The NHS agreed.", "The N.H.S. agreed."), [])
        self.assertEqual(check("The NHS agreed.", "The N.H.S. agreed.")["verdict"], "pass")

    def test_a_short_form_and_the_full_word_are_the_same_word(self):
        from ownwords import added
        before = "The office is shut on Tue, Thurs and Sat this month."
        after = "The office is shut on Tuesday, Thursday and Saturday this month."
        self.assertEqual(added.new_text(before, after), [])
        self.assertEqual(added.new_text("The finance dept and the govt paid in Sept.",
                                        "The finance department and the government paid in September."), [])
        self.assertTrue(added.new_text("The office is shut on Tue.", "The office is shut on Tue. Staff enjoyed the long free weekend."))

    BEFORE = ("The pilot ran across 12 clinics. In order to facilitate this, the team utilized a scheduling tool. "
              "Wait times may have fallen by 15%.")

    def kinds(self, after):
        return [f for f in check(self.BEFORE, after)["review"] if f["kind"] == "sentence-new"]

    def test_a_sentence_from_nowhere_is_a_point_to_review(self):
        found = self.kinds("The pilot ran across 12 clinics. The team used a scheduling tool. It helped them. "
                           "Wait times may have fallen by 15%.")
        self.assertEqual([f["detail"] for f in found], ['"It helped them."'])

    def test_a_new_claim_tucked_into_a_longer_sentence_is_reported(self):
        after = ("The pilot ran across 12 clinics. The team found this encouraging, and it used a scheduling tool. "
                 "Wait times may have fallen by 15%.")
        found = [f["detail"] for f in check(self.BEFORE, after)["review"] if f["kind"] == "part-new"]
        self.assertEqual(found, ['"The team found this encouraging"'])
        self.assertEqual(self.kinds(after), [])

    def test_a_reworded_part_is_not_reported(self):
        after = ("The pilot ran across 12 clinics, and the team used a tool for scheduling. "
                 "Wait times may have fallen by 15%.")
        self.assertEqual([f for f in check(self.BEFORE, after)["review"] if f["kind"] == "part-new"], [])

    def test_rewording_is_not_reported(self):
        self.assertEqual(self.kinds("The pilot ran in 12 clinics. The team used a tool for scheduling. "
                                    "Wait times may have fallen by 15%."), [])

    def test_same_text_reports_nothing(self):
        self.assertEqual(self.kinds(self.BEFORE), [])

    def test_a_dot_inside_a_number_does_not_split_a_sentence(self):
        from ownwords import added
        self.assertEqual(added.new_sentences("The work cost €2.4m and version v0.3 shipped.",
                                             "Version v0.3 shipped. The work cost €2.4m."), [])


class Web(unittest.TestCase):
    """The browser page, with a stand-in for the model so no model is needed."""

    DRAFT = "The pilot may cut costs by about 12% in 2024. It serves as a testament to teamwork."
    GOOD = "The pilot may cut costs by about 12% in 2024."
    BAD = "The pilot will cut costs by 15% in 2024."

    def start(self, replies):
        import threading
        from ownwords import web
        self.asked = []

        def send(messages):
            self.asked.append(messages)
            reply = replies[min(len(self.asked), len(replies)) - 1]
            if isinstance(reply, Exception):
                raise reply
            return reply

        server = web.serve(0, send, lambda: {"model": "stand-in", "running": True, "has_model": True})
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        self.base = f"http://127.0.0.1:{server.server_address[1]}"

    def call(self, path, body=None, headers=None):
        import urllib.error
        import urllib.request
        data = json.dumps(body).encode() if body is not None else None
        head = {"Content-Type": "application/json"} if body is not None else {}
        head.update(headers or {})
        try:
            with urllib.request.urlopen(urllib.request.Request(self.base + path, data, head), timeout=10) as r:
                return r.status, r.read().decode()
        except urllib.error.HTTPError as error:
            with error:
                return error.code, error.read().decode()

    def raw(self, request: bytes) -> bytes:
        import socket
        host, port = self.base.removeprefix("http://").split(":")
        with socket.create_connection((host, int(port)), timeout=5) as conn:
            conn.sendall(request)   # the connection stays open, as a browser's does
            try:
                return conn.recv(4096)
            except socket.timeout:
                return b"no answer: the server is still waiting"

    def test_a_negative_length_is_refused_at_once(self):
        self.start([self.GOOD])
        answer = self.raw(b"POST /api/check HTTP/1.1\r\nHost: 127.0.0.1\r\nContent-Type: application/json\r\n"
                          b'Content-Length: -1\r\n\r\n{"before": "Ana came.", "after": "Ana came."}')
        self.assertIn(b" 400 ", answer.split(b"\r\n")[0])

    def test_deeply_nested_json_is_refused_politely(self):
        self.start([self.GOOD])
        body = b"[" * 100000 + b"]" * 100000
        answer = self.raw(b"POST /api/check HTTP/1.1\r\nHost: 127.0.0.1\r\nContent-Type: application/json\r\n"
                          b"Content-Length: " + str(len(body)).encode() + b"\r\n\r\n" + body)
        self.assertIn(b" 400 ", answer.split(b"\r\n")[0])

    def test_the_page_opens_with_a_question_mark_after_the_address(self):
        self.start([self.GOOD])
        for path in ("/?", "/?from=bookmark", "/index.html?v=2"):
            code, page = self.call(path)
            self.assertEqual(code, 200, path)
            self.assertIn("Rewrite my text", page)
        self.assertEqual(self.call("/api/status?x=1")[0], 200)

    def test_another_must_be_a_whole_number_not_true(self):
        self.start([self.GOOD])
        from ownwords import web
        seen = []

        def send(messages):
            return self.GOOD
        send.another = lambda n: (seen.append(n), send)[1]
        server = web.serve(0, send, lambda: {})
        import threading
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        self.base = f"http://127.0.0.1:{server.server_address[1]}"
        self.assertEqual(self.call("/api/rewrite", {"text": self.DRAFT, "another": True})[0], 200)
        self.assertEqual(seen, [])
        self.assertEqual(self.call("/api/rewrite", {"text": self.DRAFT, "another": 2})[0], 200)
        self.assertEqual(seen, [2])

    def test_page_and_status(self):
        self.start([self.GOOD])
        code, page = self.call("/")
        self.assertEqual(code, 200)
        self.assertIn("Rewrite my text", page)
        self.assertIn("Open a text file", page)
        self.assertIn("The check asks you to look at this", page)
        self.assertIn("Cmd+Enter", page)
        self.assertIn("Save as a file", page)
        self.assertIn("Your text never is", page)
        self.assertTrue(json.loads(self.call("/api/status")[1])["running"])

    def test_a_link_you_follow_is_not_told_where_you_came_from(self):
        import urllib.request
        self.start([self.GOOD])
        with urllib.request.urlopen(self.base + "/", timeout=10) as reply:
            self.assertEqual(reply.headers["Referrer-Policy"], "no-referrer")

    def test_the_page_is_told_about_a_reshaped_date_in_plain_words(self):
        self.start([self.GOOD])
        code, body = self.call("/api/check", {"before": "It ran from 3 March 2025 to June 2025.",
                                              "after": "It ran from March 3 to June 2025."})
        data = json.loads(body)
        self.assertEqual((code, data["verdict"]), (200, "review"))
        self.assertIn("check which date it belongs to", json.dumps(data["findings"]))
        self.assertTrue(data["out_of_place"])
        self.assertIn("one may be in the wrong place", self.call("/")[1])

    def test_a_shorter_rewrite_is_not_called_out_of_place(self):
        self.start([self.GOOD])
        long = "The pilot may cut costs by about 12% in 2024. " + "It was a careful and thorough piece of work by all. " * 6
        data = json.loads(self.call("/api/check", {"before": long, "after": self.GOOD})[1])
        self.assertEqual((data["verdict"], data["out_of_place"]), ("review", False))

    def test_the_icon_a_browser_asks_for_is_not_an_error(self):
        self.start([self.GOOD])
        self.assertEqual(self.call("/favicon.ico")[0], 204)
        self.assertEqual(self.call("/nothing-here")[0], 404)

    def test_good_rewrite_passes_first_time(self):
        self.start([self.GOOD])
        code, body = self.call("/api/rewrite", {"text": self.DRAFT})
        data = json.loads(body)
        self.assertEqual((code, data["verdict"], data["tries"]), (200, "pass", 1))
        self.assertEqual(data["rewrite"], self.GOOD)
        self.assertLess(data["after"]["words"], data["before"]["words"])

    def test_model_is_told_what_it_changed_and_fixes_it(self):
        self.start(["Sure, here is the rewrite:\n" + self.BAD, self.GOOD])
        data = json.loads(self.call("/api/rewrite", {"text": self.DRAFT})[1])
        self.assertEqual((data["verdict"], data["tries"], data["rewrite"]), ("pass", 2, self.GOOD))
        self.assertIn("12", self.asked[1][-1]["content"])

    def test_a_rewrite_that_stays_wrong_is_shown_as_failed(self):
        self.start([self.BAD])
        data = json.loads(self.call("/api/rewrite", {"text": self.DRAFT})[1])
        self.assertEqual((data["verdict"], data["tries"]), ("fail", 3))
        self.assertTrue(any(f["kind"] == "number-lost" for f in data["findings"]))

    def test_slips_only_when_asked_and_clean_copy_is_kept(self):
        long_draft = " ".join([self.DRAFT] + ["We think the team definitely received their separate budget because it was necessary."] * 12)
        long_good = long_draft.replace(" It serves as a testament to teamwork.", "")
        self.start([long_good])
        plain_run = json.loads(self.call("/api/rewrite", {"text": long_draft})[1])
        self.assertIsNone(plain_run["with_slips"])
        asked = json.loads(self.call("/api/rewrite", {"text": long_draft, "slips": True})[1])
        self.assertEqual(asked["rewrite"], long_good)
        self.assertTrue(asked["slips"])
        self.assertNotEqual(asked["with_slips"], long_good)

    def test_model_is_asked_to_cut_a_sentence_it_added(self):
        self.start([self.GOOD + " This matters a great deal to everyone involved.", self.GOOD])
        data = json.loads(self.call("/api/rewrite", {"text": self.DRAFT})[1])
        self.assertEqual((data["verdict"], data["tries"], data["rewrite"]), ("pass", 2, self.GOOD))
        self.assertIn("This matters a great deal", self.asked[1][-1]["content"])

    def test_model_is_told_to_keep_an_honest_rewording(self):
        draft = "We face a potential challenge. The council may reduce our grant in 2027."
        honest = "But there's a possible problem ahead. The council may reduce our grant in 2027."
        self.start([honest, honest])
        data = json.loads(self.call("/api/rewrite", {"text": draft})[1])
        self.assertEqual((data["verdict"], data["rewrite"]), ("review", honest))
        asked = self.asked[1][-1]["content"]
        self.assertIn("leave it exactly as it is", asked)
        self.assertIn("Do not change it back towards the draft", asked)

    def test_model_is_asked_to_put_swapped_numbers_back(self):
        draft = "The pilot ran in 12 clinics with 40 staff."
        self.start(["The pilot ran in 40 clinics with 12 staff.", draft])
        data = json.loads(self.call("/api/rewrite", {"text": draft})[1])
        self.assertEqual((data["verdict"], data["tries"], data["rewrite"]), ("pass", 2, draft))
        self.assertIn("12 and 40 may have changed places", self.asked[1][-1]["content"])

    def test_model_is_asked_to_write_a_reshaped_date_in_full(self):
        draft = "The trial ran from 3 March 2025 to June 2025."
        self.start(["The trial ran from March 3 to June 2025.", draft])
        data = json.loads(self.call("/api/rewrite", {"text": draft})[1])
        self.assertEqual((data["verdict"], data["rewrite"]), ("pass", draft))
        self.assertIn("Write that date in full", self.asked[1][-1]["content"])

    def test_only_the_kinds_ticked_are_added(self):
        long_good = " ".join(["The plan was simple, and the team did well because it was clear."] * 14)
        self.start([long_good])
        data = json.loads(self.call("/api/rewrite", {"text": long_good, "slips": ["spacing"], "how_many": "many"})[1])
        self.assertTrue(data["slips"])
        self.assertTrue(all("space" in note for note in data["slips"]), data["slips"])
        self.assertEqual(data["with_slips"].replace(" ", ""), long_good.replace(" ", ""))
        none = json.loads(self.call("/api/rewrite", {"text": long_good, "slips": ["nonsense"]})[1])
        self.assertIsNone(none["with_slips"])

    def test_what_the_person_asks_for_reaches_the_model(self):
        self.start([self.GOOD])
        self.call("/api/rewrite", {"text": self.DRAFT, "tone": "academic", "strength": "light",
                                   "keep": ["pilot"], "sample": "I keep it short. Always have."})
        asked = self.asked[0][-1]["content"]
        for part in ("Voice: academic", "Change as little as you can", '"pilot"', "I keep it short. Always have."):
            self.assertIn(part, asked)

    def test_plain_request_adds_no_extra_asks(self):
        self.start([self.GOOD])
        self.call("/api/rewrite", {"text": self.DRAFT, "tone": "nonsense", "strength": "nonsense"})
        self.assertNotIn("What the author asked for", self.asked[0][-1]["content"])

    def test_a_word_to_keep_that_goes_missing_fails_and_is_sent_back(self):
        lost = "The trial may cut costs by about 12% in 2024."
        self.start([lost, self.GOOD])
        data = json.loads(self.call("/api/rewrite", {"text": self.DRAFT, "keep": ["pilot"]})[1])
        self.assertEqual((data["verdict"], data["tries"], data["rewrite"]), ("pass", 2, self.GOOD))
        self.assertIn('"pilot"', self.asked[1][-1]["content"])
        still = json.loads(self.call("/api/check", {"before": self.DRAFT, "after": lost, "keep": ["pilot"]})[1])
        self.assertTrue(any(f["kind"] == "kept-word-lost" for f in still["findings"]))

    def test_reading_grade_is_reported(self):
        self.start([self.GOOD])
        data = json.loads(self.call("/api/check", {"before": self.DRAFT, "after": self.GOOD})[1])
        self.assertIn("reading_grade", data["before"])

    def test_check_only(self):
        self.start([self.GOOD])
        code, body = self.call("/api/check", {"before": self.DRAFT, "after": self.BAD})
        self.assertEqual((code, json.loads(body)["verdict"]), (200, "fail"))
        self.assertEqual(self.asked, [])

    def test_report_page_can_be_saved(self):
        self.start([self.GOOD])
        code, body = self.call("/api/report", {"before": self.DRAFT, "after": self.BAD, "keep": ["pilot"]})
        self.assertEqual(code, 200)
        self.assertIn("<h1>ownwords check</h1>", body)
        self.assertIn("Failed", body)
        self.assertIn("default-src 'none'", body)
        self.assertEqual(self.call("/api/report", {"before": "", "after": "x"})[0], 400)
        self.assertEqual(self.asked, [])

    def test_check_tab_has_its_own_keep_box_and_report_button(self):
        from ownwords import web
        page = (Path(web.__file__).parent / "web.html").read_text()
        for needed in ('id="keep-check"', 'id="save-report"', '"/api/report"'):
            self.assertIn(needed, page)

    def test_refuses_what_it_should(self):
        from ownwords import web
        self.start([web.ModelError("down")])
        self.assertEqual(self.call("/api/rewrite", {"text": "  "})[0], 400)
        self.assertEqual(self.call("/api/rewrite", {"text": "x" * (web.MOST_CHARACTERS + 1)})[0], 413)
        self.assertEqual(self.call("/api/rewrite", {"text": self.DRAFT})[0], 503)
        self.assertEqual(self.call("/api/rewrite", {"text": self.DRAFT}, {"Content-Type": "text/plain"})[0], 415)
        self.assertEqual(self.call("/api/check", {"before": "a", "after": "b"}, {"Origin": "https://example.com"})[0], 403)
        self.assertEqual(self.call("/", headers={"Host": "example.com"})[0], 403)

    def test_tidy_drops_wrapping_only(self):
        from ownwords import web
        self.assertEqual(web.tidy("Here's the rewrite:\nPlain text."), "Plain text.")
        self.assertEqual(web.tidy("```\nPlain text.\n```"), "Plain text.")
        self.assertEqual(web.tidy("Sure: the team met.\nThen left."), "Sure: the team met.\nThen left.")


if __name__ == "__main__":
    unittest.main()
