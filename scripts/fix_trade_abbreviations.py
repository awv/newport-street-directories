#!/usr/bin/env python3
"""Expand abbreviated/OCR trade strings in data.csv and volume_csvs/."""

import csv
import re
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_CSV = ROOT / "data.csv"
VOL_DIR = ROOT / "volume_csvs"

REPLACEMENTS = [
    (re.compile(r"\brl['’]way\b", re.I), "Railway"),
    (re.compile(r"\b(?:drv['’]r|driv['’]r|dv['’]r|dv['’]vr)\b", re.I), "Driver"),
    (re.compile(r"\binsptr\.?(?=\b|\s|$)", re.I), "Inspector"),
    (re.compile(r"\bfnd['’]r\b", re.I), "Founder"),
    (re.compile(r"\br['’]lwy\b", re.I), "Railway"),
    (re.compile(r"\bblacksm(?:['’]h|\.)?(?=\b|\s|$)", re.I), "Blacksmith"),
    (re.compile(r"\bcoppersm(?:['’]h|\.)?(?=\b|\s|$)", re.I), "Coppersmith"),
    (re.compile(r"\bcom['’]?l\.?(?=\s+trav)", re.I), "Commercial"),
    (re.compile(r"\btrav(?:e?ll?r|l+r)\b", re.I), "Traveller"),
    (re.compile(r"\bshp\.?(?=\s+[A-Za-z])", re.I), "Ship"),
    (re.compile(r"\bgwr\b", re.I), "G.W.R."),
    (re.compile(r"\bw['’]house\b", re.I), "Warehouse"),
    (re.compile(r"\bmarr?nr\.?(?=\b|\s|$)", re.I), "Mariner"),
    (re.compile(r"\bdelr\.?(?=\b|\s|$)", re.I), "Dealer"),
    (re.compile(r"\bsurveyr\b", re.I), "Surveyor"),
    (re.compile(r"\bwhls(?:le)?\.?(?=\b|\s|$)", re.I), "Wholesale"),
    (re.compile(r"\bhrdbrsher\b", re.I), "Haberdasher"),
    (re.compile(r"\b(?:mchts|mercts|merchs)\.?(?=\b|\s|$)", re.I), "Merchants"),
    (re.compile(r"\b(?:mch|mcht|merc|merct|merc['’]t)\.?(?=\b|\s|$)", re.I), "Merchant"),
    (re.compile(r"\bdpt\.?(?=\b|\s|$)", re.I), "Depot"),
    (re.compile(r"\bbld['’]?rs\s+hlp['’]?r\b", re.I), "Builder's Helper"),
    (re.compile(r"\bbld['’]?r\b", re.I), "Builder"),
    (re.compile(r"\bbld\.?(?=\s+(?:scty|soc|society)\b)", re.I), "Building"),
    (re.compile(r"\bwagon\s+bld\.?(?=\b|\s|$)", re.I), "Wagon Builder"),
    (re.compile(r"\bconf\.?(?=\b|\s|$)", re.I), "Confectioner"),
    (re.compile(r"\bmanuf\.?(?=\s+agent\b)", re.I), "Manufacturing"),
    (re.compile(r"\bmanuf\.?(?=\b|\s|$)", re.I), "Manufacturer"),
    (re.compile(r"\bsch['’]l\s*mstr\b", re.I), "Schoolmaster"),
    (re.compile(r"\bsch['’]l\b", re.I), "School"),
    (re.compile(r"\bwide\s*\(sic\)\s*drawer\b", re.I), "Wire Drawer"),
    (re.compile(r"\bdraulic\b", re.I), "Hydraulic"),
    (re.compile(r"\bphotogrpr\b", re.I), "Photographer"),
    (re.compile(r"\baccntants\b", re.I), "Accountants"),
    (re.compile(r"\brailwy\b", re.I), "Railway"),
    (re.compile(r"\btrnr\.?(?=\b|\s|$)", re.I), "Turner"),
    (re.compile(r"\bspeclist\b", re.I), "Specialist"),
    (re.compile(r"\bstors\b", re.I), "Stores"),
    (re.compile(r"\bwks\.?(?=\b|\s|$)", re.I), "Works"),
    (re.compile(r"\bwhf\.?(?=\b|\s|$)", re.I), "Wharf"),
    (re.compile(r"\bgrd\.?(?=\b|\s|$)", re.I), "Guard"),
    (re.compile(r"\bbldng\.?(?=\b|\s|$)", re.I), "Building"),
    (re.compile(r"\bcert\.?(?=\s+[A-Za-z])", re.I), "Certified"),
    (re.compile(r"\bd['’]?l['’]?r\.?(?=\b|\s|$)", re.I), "Dealer"),
    (re.compile(r"\bm['’]?ngr\.?(?=\b|\s|$)", re.I), "Manager"),
    (re.compile(r"\bbutc['’]r\b", re.I), "Butcher"),
    (re.compile(r"\bcarp[en]*['’]?t['’]?r\b", re.I), "Carpenter"),
    (re.compile(r"\bsol['’]?tr['’]s\b", re.I), "Solicitor's"),
    (re.compile(r"\bsol['’]?trs\b", re.I), "Solicitors"),
    (re.compile(r"\bsol['’]?tr\b", re.I), "Solicitor"),
    (re.compile(r"\bd['’]vr\.?(?=\b|\s|$)", re.I), "Driver"),
    (re.compile(r"\bcoachb['’]ldr\b", re.I), "Coachbuilder"),
    (re.compile(r"\bb['’]ldr\b", re.I), "Builder"),
    (re.compile(r"\buphols['’]trer\b", re.I), "Upholsterer"),
    (re.compile(r"\bdeco['’]r\b", re.I), "Decorator"),
    (re.compile(r"\bcash['’]r\b", re.I), "Cashier"),
    (re.compile(r"\b(?:rway|rlway|rlwy|rly)\.?(?=\s|$)", re.I), "Railway"),
    (re.compile(r"\belec\.?(?=\s+(?:eng|engr|engnr|fitter|works))", re.I), "Electrical"),
    (re.compile(r"\b(?:engrs|engnrs)\.?(?=\b|\s|$)", re.I), "Engineers"),
    (re.compile(r"\b(?:engr|engnr)\.?(?=\b|\s|$)", re.I), "Engineer"),
    (re.compile(r"\b(?:drvr|dvr)\.?(?=\b|\s|$)", re.I), "Driver"),
    (re.compile(r"\bmerchts\.?(?=\b|\s|$)", re.I), "Merchants"),
    (re.compile(r"\b(?:mercht|mer\.)(?=\s|$)", re.I), "Merchant"),
    (re.compile(r"\b(?:proprs|proptrs|proprors)\.?(?=\b|\s|$)", re.I), "Proprietors"),
    (re.compile(r"\b(?:propr|proptr|proprtr)\.?(?=\b|\s|$)", re.I), "Proprietor"),
    (re.compile(r"\bnewsagts\.?(?=\b|\s|$)", re.I), "Newsagents"),
    (re.compile(r"\bnewsagt\.?(?=\b|\s|$)", re.I), "Newsagent"),
    (re.compile(r"\bagts\.?(?=\b|\s|$)", re.I), "Agents"),
    (re.compile(r"\bagt\.?(?=\b|\s|$)", re.I), "Agent"),
    (re.compile(r"\b(?:confr|conftr|confectnr|confectner)\.?(?=\b|\s|$)", re.I), "Confectioner"),
    (re.compile(r"\b(?:mftrs|manfrs|mfrs)\.?(?=\b|\s|$)", re.I), "Manufacturers"),
    (re.compile(r"\b(?:mftr|mft|manufter|manfr|mfr)\.?(?=\b|\s|$)", re.I), "Manufacturer"),
    (re.compile(r"\bgenl\.?(?=\b|\s|$|\.)", re.I), "General"),
    (re.compile(r"\binsur\.?(?=\b|\s|$)", re.I), "Insurance"),
    (re.compile(r"\bins\.?(?=\s+(?:agent|agt|broker|supt|inspector|manager))", re.I), "Insurance"),
    (re.compile(r"\bsupt\.?(?=\b|\s|$)", re.I), "Superintendent"),
    (re.compile(r"\bwareho['’]?man\b", re.I), "Warehouseman"),
    (re.compile(r"\bwareho\.?(?=\b|\s|$)", re.I), "Warehouse"),
    (re.compile(r"\b(?:carptr|carpntr)\.?(?=\b|\s|$)", re.I), "Carpenter"),
    (re.compile(r"\bjoinr\.?(?=\b|\s|$)", re.I), "Joiner"),
    (re.compile(r"\bpntrs\.?(?=\b|\s|$)", re.I), "Painters"),
    (re.compile(r"\bpntr\.?(?=\b|\s|$)", re.I), "Painter"),
    (re.compile(r"\b(?:makr|mkr)\.?(?=\b|\s|$)", re.I), "Maker"),
    (re.compile(r"\btobacnst\.?(?=\b|\s|$)", re.I), "Tobacconist"),
    (re.compile(r"\bw['’]r?fingers\b", re.I), "Wharfingers"),
    (re.compile(r"\blab(?:ou)?['’]r(?:er)?\b", re.I), "Labourer"),
    (re.compile(r"\bcheck['’]r\b", re.I), "Checker"),
    (re.compile(r"\bchaff['’]r\b", re.I), "Chauffeur"),
    (re.compile(r"\bconf['’]rs\b", re.I), "Confectioners"),
    (re.compile(r"\beng['’]r\b", re.I), "Engineer"),
    (re.compile(r"\bbldrs['’]", re.I), "Builders'"),
    (re.compile(r"\bcondt['’]r\b", re.I), "Conductor"),
    (re.compile(r"\bdecor['’]t['’]r\b", re.I), "Decorator"),
    (re.compile(r"\bmech['’]nc\b", re.I), "Mechanic"),
    (re.compile(r"\bship['’]r\b", re.I), "Shipper"),
    (re.compile(r"\bboilerm['’]kr\b", re.I), "Boilermaker"),
    (re.compile(r"\bironm['’]r\b", re.I), "Ironmonger"),
    (re.compile(r"\binspt['’]r\b", re.I), "Inspector"),
    (re.compile(r"\bwareh['’]seman\b", re.I), "Warehouseman"),
    (re.compile(r"\bironf['’]d['’]r\b", re.I), "Ironfounder"),
    (re.compile(r"\bgreeng['’]er\b", re.I), "Greengrocer"),
    (re.compile(r"\bcraned['’]vr\b", re.I), "Crane Driver"),
    (re.compile(r"\btelegrap['’]st\b", re.I), "Telegraphist"),
    (re.compile(r"\bfurnishr\b", re.I), "Furnisher"),
    (re.compile(r"\bgangr\b", re.I), "Ganger"),
    (re.compile(r"\bmakrs\b", re.I), "Makers"),
    (re.compile(r"\bemplyee\b", re.I), "Employee"),
    (re.compile(r"\bnewsagnt\b", re.I), "Newsagent"),
    (re.compile(r"\bchandlr\b", re.I), "Chandler"),
    (re.compile(r"\bjewellr\b", re.I), "Jeweller"),
    (re.compile(r"\berectr\b", re.I), "Erector"),
    (re.compile(r"\bshipchandlrs\b", re.I), "Shipchandlers"),
    (re.compile(r"\btemprance\b", re.I), "Temperance"),
    (re.compile(r"\bforema\b", re.I), "Foreman"),
    (re.compile(r"\btelegrph\b", re.I), "Telegraph"),
    (re.compile(r"\bpostmastr\b", re.I), "Postmaster"),
    (re.compile(r"\bhelpr\b", re.I), "Helper"),
    (re.compile(r"\bfoundrs\b", re.I), "Founders"),
    (re.compile(r"\bmechn\.?(?=\b|\s|$)", re.I), "Mechanic"),
    (re.compile(r"\brailwaym\b", re.I), "Railwayman"),
    (re.compile(r"\bstonem\b", re.I), "Stonemason"),
    (re.compile(r"\bbirm['’]gham\b", re.I), "Birmingham"),
    (re.compile(r"\bi['’]worker\b", re.I), "Ironworker"),
    (re.compile(r"\bi,\s*worker\b", re.I), "Ironworker"),
    (re.compile(r"\bcochbldr\b", re.I), "Coachbuilder"),
    (re.compile(r"\bcachbldr\b", re.I), "Coachbuilder"),
    (re.compile(r"\bcarp['’]tr\b", re.I), "Carpenter"),
    (re.compile(r"\bcoal\s+f['’]man\b", re.I), "Coal Foreman"),
    (re.compile(r"\bmac['’]st\b", re.I), "Machinist"),
    (re.compile(r"\btrav['’]lr\b", re.I), "Traveller"),
    (re.compile(r"\brlyman\b", re.I), "Railwayman"),
    (re.compile(r"railwy['’]?yman", re.I), "Railwayman"),
    (re.compile(r"\bbus\s+cond\.?(?=\b|\s|$)", re.I), "Bus Conductor"),
    (re.compile(r"\bplastr['’]?r?\b", re.I), "Plasterer"),
    (re.compile(r"\bice\s+crm\s+vr\.?(?=\b|\s|$)", re.I), "Ice Cream Vendor"),
    (re.compile(r"\bacet\.?\s+br(?:nr)?\.?(?=\b|\s|$)", re.I), "Acetylene Burner"),
    (re.compile(r"\bglass\s+worker\.", re.I), "Glass Worker"),
    (re.compile(r"\bblr\.?\s+cleaner\b", re.I), "Boiler Cleaner"),
    (re.compile(r"\btrss\.?(?=\b|\s|$)", re.I), "Tailoress"),
    (re.compile(r"\bcom\.?\s+agent\b", re.I), "Commercial Agent"),
    (re.compile(r"\bbrklr\.?(?=\b|\s|$)", re.I), "Bricklayer"),
    (re.compile(r"\bgas\s+wks\.?(?=\b|\s|$)", re.I), "Gas Works"),
    (re.compile(r"\btram\s+dr\.?(?=\b|\s|$)", re.I), "Tram Driver"),
    (re.compile(r"\btram\s+con\.?(?=\b|\s|$)", re.I), "Tram Conductor"),
    (re.compile(r"\bballast\s+grd\.?(?=\b|\s|$)", re.I), "Ballast Guard"),
    (re.compile(r"\bstore\s+kpr\.?(?=\b|\s|$)", re.I), "Store Keeper"),
    (re.compile(r"\bbeef\s+retailer\b", re.I), "Beer Retailer"),
    (re.compile(r"\bins['’]nce\s+agent\b", re.I), "Insurance Agent"),
    (re.compile(r"\brly\.?\s+porter\b", re.I), "Railway Porter"),
    (re.compile(r"\brlwy['’]?man\b", re.I), "Railwayman"),
    (re.compile(r"\bgard['’]?n[e']?r\b", re.I), "Gardener"),
    (re.compile(r"\bcoal\s+tipr\.?(?=\b|\s|$)", re.I), "Coal Tipper"),
    (re.compile(r"\bcontractr\.?(?=\b|\s|$)", re.I), "Contractor"),
    (re.compile(r"\bB\.?\s*&\s*M\.?\s*R\.?(?=\b|\s|$)", re.I), "Brecon & Merthyr Railway"),
    (re.compile(r"\bboot\s*rep['’]?rs\b", re.I), "Boot Repairers"),
    (re.compile(r"\bboot\s*rep['’]?r\.?(?=\b|\s|$)", re.I), "Boot Repairer"),
    (re.compile(r"\bstat['’]?nrs\b", re.I), "Stationers"),
    (re.compile(r"\bstat['’]?nr\.?(?=\b|\s|$)", re.I), "Stationer"),
    (re.compile(r"\bst['’\.]?mason\b", re.I), "Stonemason"),
    (re.compile(r"\benginedrvr\b", re.I), "Engine Driver"),
    (re.compile(r"\btelegraphst\b", re.I), "Telegraphist"),
    (re.compile(r"\bsignwtr\b", re.I), "Sign Writer"),
    (re.compile(r"\bstockbrkr\b", re.I), "Stockbroker"),
    (re.compile(r"\bhelvemkrs\b", re.I), "Helve Makers"),
    (re.compile(r"\b(?:confctnrs|confrs)\b", re.I), "Confectioners"),
    (re.compile(r"\bslatewkr\b", re.I), "Slate Worker"),
    (re.compile(r"\bcarptrs\b", re.I), "Carpenters"),
    (re.compile(r"\bbricklr\b", re.I), "Bricklayer"),
    (re.compile(r"\bshipchanlr\b", re.I), "Shipchandler"),
    (re.compile(r"\bcoachpaintr\b", re.I), "Coachpainter"),
    (re.compile(r"\bmillwrgt\b", re.I), "Millwright"),
    (re.compile(r"\bbarmn\b", re.I), "Barman"),
    (re.compile(r"\bsurvyr\b", re.I), "Surveyor"),
    (re.compile(r"\bsecy\.?(?=\b|\s|$)", re.I), "Secretary"),
    (re.compile(r"\blbr\.?(?=\b|\s|$)", re.I), "Labourer"),
    (re.compile(r"\bwidw\.?(?=\b|\s|$)", re.I), "Widow"),
    (re.compile(r"\bnewsagts\b", re.I), "Newsagents"),
    (re.compile(r"\bbrickburnr\b", re.I), "Brickburner"),
    (re.compile(r"\bupholstrs\b", re.I), "Upholsterers"),
    (re.compile(r"\bcoppersmth\b", re.I), "Coppersmith"),
    (re.compile(r"\bhorsebrkr\b", re.I), "Horsebreaker"),
    (re.compile(r"\bshipbr(?:o)?ks\b", re.I), "Shipbrokers"),
    (re.compile(r"\bbrewrs\b", re.I), "Brewers"),
    (re.compile(r"\bhattrs\b", re.I), "Hatters"),
    (re.compile(r"\bpaintrs\b", re.I), "Painters"),
    (re.compile(r"\bironmongs\b", re.I), "Ironmongers"),
    (re.compile(r"\bauctns\b", re.I), "Auctioneers"),
    (re.compile(r"\bfishmmgr\b", re.I), "Fishmonger"),
    (re.compile(r"\bwatchmkrs\b", re.I), "Watchmakers"),
    (re.compile(r"\bbookselr\b", re.I), "Bookseller"),
    (re.compile(r"\barchit\.?(?=\b|\s|$)", re.I), "Architect"),
    (re.compile(r"\bshopmanr\b", re.I), "Shopman"),
    (re.compile(r"\bbrickmakr\b", re.I), "Brickmaker"),
    (re.compile(r"\bcarpenr\b", re.I), "Carpenter"),
    (re.compile(r"\bnurseryn\b", re.I), "Nurseryman"),
    (re.compile(r"\btobacongt\b", re.I), "Tobacconist"),
    (re.compile(r"\bfruit['’]?e?r\.?(?=\b|\s|$)", re.I), "Fruiterer"),
    (re.compile(r"\bship\s+reprirrs\b", re.I), "Ship Repairers"),
    (re.compile(r"\bshipcarptnr\b", re.I), "Ship Carpenter"),
    (re.compile(r"\bcarptnr\b", re.I), "Carpenter"),
    (re.compile(r"\bcab\s+proptrs\b", re.I), "Cab Proprietors"),
    (re.compile(r"\bassistant\.?\s+schlmstr\b", re.I), "Assistant Schoolmaster"),
    (re.compile(r"\bschlmstr\b", re.I), "Schoolmaster"),
    (re.compile(r"\bschoolmr\b", re.I), "Schoolmaster"),
    (re.compile(r"\b(?:iromvorker|ironwkr)\b", re.I), "Ironworker"),
    (re.compile(r"\bcaretakr\b", re.I), "Caretaker"),
    (re.compile(r"\bmers\.?(?=\b|\s|$)", re.I), "Merchants"),
    (re.compile(r"\bcert,?\s+nurse\b", re.I), "Certified Nurse"),
    (re.compile(r"\bpaintr\b", re.I), "Painter"),
    (re.compile(r"\bplumbr\b", re.I), "Plumber"),
    (re.compile(r"\bcoachbuildr\b", re.I), "Coachbuilder"),
    (re.compile(r"\bcarriage\s+buildr\b", re.I), "Carriage Builder"),
    (re.compile(r"\benginr\b", re.I), "Engineer"),
    (re.compile(r"\bmouldr\b", re.I), "Moulder"),
    (re.compile(r"\bloco\.?\s+fittr\b", re.I), "Locomotive Fitter"),
    (re.compile(r"\bgasfitt?r\b", re.I), "Gasfitter"),
    (re.compile(r"\bpipe\s+fittr\b", re.I), "Pipe Fitter"),
    (re.compile(r"\bfittr\b", re.I), "Fitter"),
    (re.compile(r"\bbottlemakr\b", re.I), "Bottlemaker"),
    (re.compile(r"\bbootmakr\b", re.I), "Bootmaker"),
    (re.compile(r"\bnailmakr\b", re.I), "Nailmaker"),
    (re.compile(r"\bbasketmakr\b", re.I), "Basketmaker"),
    (re.compile(r"\bwatchmakr\b", re.I), "Watchmaker"),
    (re.compile(r"\bblrmakr\b", re.I), "Boilermaker"),
    (re.compile(r"\bchairmakr\b", re.I), "Chairmaker"),
    (re.compile(r"\bropemakr\b", re.I), "Ropemaker"),
    (re.compile(r"\bcabinetmakr\b", re.I), "Cabinetmaker"),
    (re.compile(r"\bbookbndr\b", re.I), "Bookbinder"),
    (re.compile(r"\bprintr\b", re.I), "Printer"),
    (re.compile(r"\bvarnishr\b", re.I), "Varnisher"),
    (re.compile(r"\bgrocr\b", re.I), "Grocer"),
    (re.compile(r"\bbeer\s+retailr\b", re.I), "Beer Retailer"),
    (re.compile(r"\boutfittr\b", re.I), "Outfitter"),
]

EXACT_TRADE_OVERRIDES = {
    "milkman, &c.": "Milkman, &c.",
    "warehoman": "Warehouseman",
    "timekeeper,": "Timekeeper",
    "photophr": "Photographer",
    "govt. auditr": "Government Auditor",
    "confctr.": "Confectioner",
    "fitters, etc.": "Fitters, Etc.",
    "gasworkr": "Gasworker",
    "signwriters, painters, etc.": "Signwriters, Painters, Etc.",
    "buttermchts": "Buttermerchants",
    "accountt": "Accountant",
    "pawn brokers and outfitters": "Pawn Brokers and Outfitters",
    "laber": "Labourer",
    "ironwrkr j": "Ironworker",
    "mgr.": "Manager",
    "shearr": "Shearer",
    "director of higher education": "Director of Higher Education",
    "vice chairman": "Vice Chairman",
    "ship chandlers, etc.": "Ship Chandlers, Etc.",
    "iron foundr": "Iron Founder",
    "blders yard": "Builders Yard",
    "buildrs yd": "Builders Yard",
    "coal trimr.": "Coal Trimmer",
    "greengr.": "Greengrocer",
    "turner, etc.": "Turner, Etc.",
    "insptr.": "Inspector",
    "managr": "Manager",
    "raily guard": "Railway Guard",
    "sergeant mjr.": "Sergeant Major",
    "tailor, clothiers, etc.": "Tailor, Clothiers, Etc.",
    "civil engineers, &c.": "Civil Engineers, &c.",
    "bookseller, stationer, printer, etc.": "Bookseller, Stationer, Printer, Etc.",
    "solicitors (22)": "Solicitors",
    "architects and surveyors": "Architects and Surveyors",
    "accountant and auditor (17)": "Accountant And Auditor",
    "patent agent": "Patent Agent",
    "photogrphrs": "Photographers",
    "hatters, hosiers, etc.": "Hatters, Hosiers, Etc.",
    "hatter, &c.": "Hatter, &c.",
    "silversmith, etc.": "Silversmith, Etc.",
    "mining engineers": "Mining Engineers",
    "chemists": "Chemists",
    "seaman.": "Seaman",
    "fish mongers, poulterers, etc": "Fish Mongers, Poulterers, Etc",
    "corn seed, & flour merchants": "Corn Seed, & Flour Merchants",
    "laborr": "Labourer",
    "general grocer": "General Grocer",
    "shopkeepr": "Shopkeeper",
    "w. bootmaker": "Bootmaker",
    "brickworks": "Brickworks",
    "boilermrkr": "Boilermaker",
    "wheelwrght": "Wheelwright",
    "printer, stationer, etc.": "Printer, Stationer, Etc.",
    "shipbrkr, &c": "Shipbroker, &c",
    "shipbrokers & coal merchants": "Shipbrokers & Coal Merchants",
    "shipbrokers, etc,": "Shipbrokers, Etc.",
    "pit wood, and general merchant": "Pit Wood, and General Merchant",
    "coal and pit wood merchants, shipbrokers, etc.": "Coal and Pit Wood Merchants, Shipbrokers, Etc.",
    "builders merchants, also ironmgrs": "Builders Merchants, Also Ironmongers",
    "coach blders": "Coach Builders",
    "consulting electrical engnrs.": "Consulting Electrical Engineers",
    "corn merct.": "Corn Merchant",
    "shop & office fitters": "Shop & Office Fitters",
    "boot finishr": "Boot Finisher",
    "baker,": "Baker",
    "engineers, &c": "Engineers, &c",
    "manager (37)": "Manager",
    "incorporated accountants (24)": "Incorporated Accountants",
    "house and estate agent (13)": "House And Estate Agent",
    "architects (23)": "Architects",
    "printer, and stationer": "Printer and Stationer",
    "ladies and childrens outfitting& baby linen": "Ladies and Childrens Outfitting & Baby Linen",
    "piano forte and music whouse": "Piano Forte and Music Warehouse",
    "contractors, &c.": "Contractors, &c.",
    "artists and photographers": "Artists and Photographers",
    "drapers, milliners & dressmakers": "Drapers, Milliners & Dressmakers",
    "auctioneers, accountants, &c": "Auctioneers, Accountants, &c",
    "superintendnt": "Superintendent",
    "tobacconists and hairdressers": "Tobacconists and Hairdressers",
    "goldsmths": "Goldsmiths",
    "ironmongers, &c.": "Ironmongers, &c.",
    "house furnr": "House Furnishers",
    "coal merchant and ship broker": "Coal Merchant and Ship Broker",
    "milliners, etc.": "Milliners, Etc.",
    "fish monger, etc.": "Fish Monger, Etc.",
    "potato merchant, fruiterer, etc.": "Potato Merchant, Fruiterer, Etc.",
    "hardware & music warehouse": "Hardware & Music Warehouse",
    "china dealer, etc.": "China Dealer, Etc.",
    "tobacnist": "Tobacconist",
    "photogphrs.": "Photographers",
    "gilder, &c.": "Gilder, &c.",
    "milliners, &c.": "Milliners, &c.",
    "china dealer, &c.": "China Dealer, &c.",
    "baker, etc.": "Baker, Etc.",
    "electric engr.": "Electrical Engineer",
    "fitters turner": "Fitters Turner",
    "ostler": "Ostler",
    "milkvendr": "Milk Vendor",
    "undertakers, etc.": "Undertakers, Etc.",
    "boiler makers helper": "Boiler Makers Helper",
    "wheel wgt": "Wheelwright",
    "vaccination officer": "Vaccination Officer",
    "pattnmaker": "Patternmaker",
    "signlman": "Signalman",
    "wheelwgts": "Wheelwrights",
    "gen. mrcht": "General Merchant",
    "linesmen": "Linesmen",
    "wheelwghts": "Wheelwrights",
    "butcher, etc.": "Butcher, Etc.",
    "milliner, etc.": "Milliner, Etc.",
    "confectnrs.": "Confectioners",
    "steel worker": "Steel Worker",
    "docker": "Docker",
    "p.o.": "P.O.",
    "steelworker": "Steelworker",
    "fitter's helper": "Fitter's Helper",
    "boot repairer": "Boot Repairer",
    "lorry driver": "Lorry Driver",
    "ironworkr": "Ironworker",
    "garage": "Garage",
    "pilot's man": "Pilot's Man",
    "blrmaker": "Boilermaker",
    "master mariner": "Master Mariner",
    "civil servant": "Civil Servant",
    "stlwkr": "Steelworker",
    "bus driver": "Bus Driver",
    "shipwgt": "Shipwright",
    "irnwkr": "Ironworker",
    "carpentr": "Carpenter",
    "grocer's assistant": "Grocer's Assistant",
    "platelyr": "Platelayer",
    "grocer": "Grocer",
    "j.p.": "J.P.",
    "engineerdriver": "Engineer Driver",
    "pilot's assistant": "Pilot's Assistant",
    "boot maker": "Boot Maker",
    "pawnbroker and outfitter": "Pawnbroker and Outfitter",
    "newsagent and tobacconist": "Newsagent and Tobacconist",
    "wine and spirit merchants": "Wine and Spirit Merchants",
    "gen shop": "General Shop",
    "shipcarptr": "Ship Carpenter",
    "seamn": "Seaman",
    "bricklyr": "Bricklayer",
    "shipcarpenter": "Ship Carpenter",
    "steelwrkr": "Steelworker",
    "tailor": "Tailor",
    "p.o. clerk": "P.O. Clerk",
    "boat man": "Boat Man",
    "cargo worker": "Cargo Worker",
    "gwr": "G.W.R.",
    "confectionr": "Confectioner",
    "commercial traveller": "Commercial Traveller",
    "dairy man": "Dairy Man",
    "hoist man": "Hoist Man",
    "electrical engineer": "Electrical Engineer",
    "commission agent": "Commission Agent",
    "shunter g.w.r.": "Shunter G.W.R.",
    "clerk": "Clerk",
    "stock and share brokers": "Stock and Share Brokers",
    "corn and seed merchants": "Corn and Seed Merchants",
    "grocer &c": "Grocer &c",
    "dock man": "Dock Man",
    "machnst": "Machinist",
    "prof. music": "Professor of Music",
    "market gardener": "Market Gardener",
    "chemist and druggist": "Chemist and Druggist",
    "police constable": "Police Constable",
    "gaswkr": "Gasworker",
    "ironwnkr": "Ironworker",
    "bd. of trade": "Board of Trade",
    "ironrwkr": "Ironworker",
    "engnr": "Engineer",
    "tube worker": "Tube Worker",
    "labrer": "Labourer",
    "fitter's hlp": "Fitter's Helper",
    "berthing mas": "Berthing Master",
    "schoolmastr": "Schoolmaster",
    "glass wks": "Glass Works",
    "electcn": "Electrician",
    "confectnr": "Confectioner",
    "greengrcr": "Greengrocer",
    "mason's labourer": "Mason's Labourer",
    "inspectr": "Inspector",
    "shipwrt": "Shipwright",
    "railway man": "Railway Man",
    "coal trimr": "Coal Trimmer",
    "warehsman": "Warehouseman",
    "ship's painter": "Ship's Painter",
    "builder's yard": "Builder's Yard",
    "engine man": "Engine Man",
    "police sgt": "Police Sergeant",
    "goods grd": "Goods Guard",
    "engine dr": "Engine Driver",
    "shipwrigt": "Shipwright",
    "lath render": "Lath Render",
    "travelling draper": "Travelling Draper",
    "agent": "Agent",
    "car man": "Car Man",
    "greengcr": "Greengrocer",
    "fitter's helpr": "Fitter's Helper",
    "carpenter's shop": "Carpenter's Shop",
    "fancy rep": "Fancy Repository",
    "shoemaker": "Shoemaker",
    "motor man": "Motor Man",
    "painter &c": "Painter &c",
    "civil serv": "Civil Servant",
    "dos wks": "Dos Works",
    "haulr": "Haulier",
    "boot and shoemaker": "Boot and Shoemaker",
    "quarry man": "Quarry Man",
    "supervisor": "Supervisor",
    "trimr": "Trimmer",
    "engineer dr": "Engine Driver",
    "greengrocer": "Greengrocer",
    "ship and insurance brokers": "Ship and Insurance Brokers",
    "baker &c": "Baker &c",
    "tubeworker": "Tubeworker",
    "confctr": "Confectioner",
    "clerk g.w.r.": "Clerk G.W.R.",
    "shipowners and brokers": "Shipowners and Brokers",
    "builder's yd": "Builder's Yard",
    "guard, g.w.r.": "Guard G.W.R.",
    "ladies' sch": "Ladies' School",
    "bank clerk": "Bank Clerk",
    "carpenter": "Carpenter",
    "road man": "Road Man",
    "tubewkr": "Tubeworker",
    "holder-up": "Holder-up",
    "linotype operator": "Linotype Operator",
    "glass blowr": "Glass Blower",
    "storekpr": "Storekeeper",
    "glass blr": "Glass Blower",
    "ship's steward": "Ship's Steward",
    "school for girls": "School for Girls",
    "wire man": "Wire Man",
    "slinger": "Slinger",
    "surgeon": "Surgeon",
    "coaltrmr": "Coaltrimmer",
    "tally clerk": "Tally Clerk",
    "glassblwr": "Glassblower",
    "irondressr": "Irondresser",
    "sugar boilr": "Sugar Boiler",
    "carpt": "Carpenter",
    "machst": "Machinist",
    "coal merchnt": "Coal Merchant",
    "cab man": "Cab Man",
    "cellar man": "Cellar Man",
    "general stores": "General Stores",
    "engr": "Engineer",
    "glasswkr": "Glassworker",
    "orb wks": "Orb Works",
    "engineer dr.": "Engine Driver",
    "refreshmnts": "Refreshments",
    "rly clerk": "Railway Clerk",
    "pilot": "Pilot",
    "mgr": "Manager",
    "chimney swp": "Chimney Sweep",
    "rly guard": "Railway Guard",
    "plasterer's yard": "Plasterer's Yard",
    "foundry man": "Foundry Man",
    "blacksmth": "Blacksmith",
    "shopkpr": "Shopkeeper",
    "conf": "Confectioner",
    "tobacconist & confectioner": "Tobacconist & Confectioner",
    "ship repr": "Ship Repairer",
    "van man": "Van Man",
    "stocktkr": "Stocktaker",
    "cranedvr": "Cranedriver",
    "shipbrkr": "Shipbroker",
    "builder": "Builder",
    "iworker": "Ironworker",
    "motor dr": "Motor Driver",
    "fitters' hlp": "Fitters' Helper",
    "bricklayr": "Bricklayer",
    "corporation employee": "Corporation Employee",
    "van driver": "Van Driver",
    "weigh man": "Weigh Man",
    "brklyr": "Bricklayer",
    "rubberwkr": "Rubberworker",
    "leather dresr": "Leather Dresser",
    "confectnrs": "Confectioners",
    "berthing mas.": "Berthing Master",
    "rly inspector": "Railway Inspector",
    "shipcarpentr": "Shipcarpenter",
    "tailor and draper": "Tailor and Draper",
    "lodgings": "Lodgings",
    "btchr": "Butcher",
    "hairdsr": "Hairdresser",
    "gen. shop": "General Shop",
    "lamp lighter": "Lamp Lighter",
    "sanitary inspector": "Sanitary Inspector",
    "builders merchants": "Builders Merchants",
    "fuelworker": "Fuelworker",
    "trvlr": "Traveller",
    "strkpr": "Storekeeper",
    "warehsm": "Warehouseman",
    "cafe": "Cafe",
    "upholstr": "Upholsterer",
    "mat and bag merchants": "Mat and Bag Merchants",
    "prov. merchant": "Provision Merchant",
    "dyeing and cleaning works": "Dyeing and Cleaning Works",
    "tobacconist and confectioner": "Tobacconist and Confectioner",
    "dyers and cleaners": "Dyers and Cleaners",
    "ship's cook": "Ship's Cook",
    "steward": "Steward",
    "draper &c": "Draper &c",
    "haulage contractor": "Haulage Contractor",
    "ironwk": "Ironworker",
    "coal merc": "Coal Merchant",
    "ladies hairdresser": "Ladies Hairdresser",
    "mkt gardener": "Market Gardener",
    "builder & contractor": "Builder & Contractor",
    "glass wk": "Glass Worker",
    "wagon rep": "Wagon Repairer",
    "window clr": "Window Cleaner",
    "sugar blr": "Sugar Boiler",
    "tram condctr": "Tram Conductor",
    "painter g.w.r.": "Painter G.W.R.",
    "proprietor": "Proprietor",
    "rubber wks": "Rubber Works",
    "grocers and provision merchants": "Grocers and Provision Merchants",
    "haulier and coal merchant": "Haulier and Coal Merchant",
    "clerk p.o.": "Clerk P.O.",
    "confectioner and restaurant": "Confectioner and Restaurant",
    "coal shipping staithes (5)": "Coal Shipping Staithes",
    "printing wks": "Printing Works",
    "insuranceagent": "Insurance Agent",
    "confectioner": "Confectioner",
    "chemists and druggists": "Chemists and Druggists",
    "store keeper": "Store Keeper",
    "(j) carpenter": "Carpenter",
    "draper": "Draper",
    "lamplightr": "Lamplighter",
    "boot and shoe maker": "Boot and Shoe Maker",
    "cabinet makers and upholsterers": "Cabinet Makers and Upholsterers",
    "baker &c": "Baker",
    "school teacher": "School Teacher",
    "manager": "Manager",
    "registrar of births and deaths": "Registrar of Births and Deaths",
    "ships painter": "Ships Painter",
    "optician and chronometer maker": "Optician and Chronometer Maker",
    "carpenters and builders": "Carpenters and Builders",
    "coaltrimmer": "Coal Trimmer",
    "loco. foreman": "Locomotive Foreman",
    "auctioneer and accountant": "Auctioneer and Accountant",
    "bookseller and fancy repository": "Bookseller and Fancy Repository",
    "orb works": "Orb Works",
    "beer retailer": "Beer Retailer",
    "tailor and outfitter": "Tailor and Outfitter",
    "builders yard": "Builders Yard",
    "saddler and harness maker": "Saddler and Harness Maker",
    "grocer and confectioner": "Grocer and Confectioner",
    "timber and slate merchants": "Timber and Slate Merchants",
    "watchmaker and jeweller": "Watchmaker and Jeweller",
    "baker and confectioner": "Baker and Confectioner",
    "professor of music": "Professor of Music",
    "butcher": "Butcher",
    "architect and surveyor": "Architect and Surveyor",
    "draper and milliner": "Draper and Milliner",
    "grocer and baker": "Grocer and Baker",
    "hairdresser and tobacconist": "Hairdresser and Tobacconist",
    "drapers and milliners": "Drapers and Milliners",
    "grocer &c.": "Grocer",
    "irnwk": "Ironworker",
    "pastry cooks": "Pastry Cooks",
    "coal agent": "Coal Agent",
    "grocers": "Grocers",
    "grocer and tea dealer": "Grocer and Tea Dealer",
    "dressmaker": "Dressmaker",
    "laundress": "Laundress",
    "lodging house keeper": "Lodging House Keeper",
    "grocer, &c.": "Grocer",
    "caretaker": "Caretaker",
    "baker, grocer and confectioner": "Baker, Grocer and Confectioner",
    "travlr.": "Traveller",
    "contractor": "Contractor",
    "dress and mantle maker": "Dress and Mantle Maker",
    "milliner": "Milliner",
    "accountant": "Accountant",
    "day school": "Day School",
    "grocer & baker": "Grocer & Baker",
    "superintendent": "Superintendent",
    "nurseryman": "Nurseryman",
    "watchmakers": "Watchmakers",
    "milliner and dressmaker": "Milliner and Dressmaker",
    "mason": "Mason",
    "ironmonger": "Ironmonger",
    "baker and grocer": "Baker and Grocer",
    "green grocer": "Green Grocer",
    "blacksmith": "Blacksmith",
    "straw bonnet maker": "Straw Bonnet Maker",
    "collector of taxes": "Collector of Taxes",
    "n.s.p.c.c.": "N.S.P.C.C.",
    "boarding and day school": "Boarding and Day School",
    "fancy drapery and millinery": "Fancy Drapery and Millinery",
    "printer and stationer": "Printer and Stationer",
    "hairdresser": "Hairdresser",
    "watch and clock maker": "Watch and Clock Maker",
    "tram conductor": "Tram Conductor",
    "acetylene burner": "Acetylene Burner",
    "bailiff": "Bailiff",
    "solicitor": "Solicitor",
    "cabinet maker": "Cabinet Maker",
    "baker": "Baker",
    "fishmonger and fruiterer": "Fishmonger and Fruiterer",
    "surgeon dentist": "Surgeon Dentist",
    "hay dealer": "Hay Dealer",
    "seedsman": "Seedsman",
    "widow": "Widow",
    "basket maker": "Basket Maker",
    "linen and woollen draper": "Linen and Woollen Draper",
    "farmer": "Farmer",
    "harbour master": "Harbour Master",
    "pawnbroker": "Pawnbroker",
    "painter and glazier": "Painter and Glazier",
    "shipping agent": "Shipping Agent",
    "china and earthenware dealer": "China and Earthenware Dealer",
    "ballast master": "Ballast Master",
    "foreman": "Foreman",
    "painter": "Painter",
    "tea dealer and draper": "Tea Dealer and Draper",
    "tiler and plasterer": "Tiler and Plasterer",
    "junior": "Junior",
    "shoe maker": "Shoe Maker",
    "basket makers": "Basket Makers",
    "restaurant": "Restaurant",
    "physician and surgeon": "Physician and Surgeon",
    "marble wks": "Marble Works",
    "guard brecon & merthyr railway": "Guard Brecon & Merthyr Railway",
    "labourer": "Labourer",
    "colliery proprietors": "Colliery Proprietors",
    "bookseller, stationer, and printer": "Bookseller, Stationer, and Printer",
    "teacher": "Teacher",
    "boot and shoe manufacturer": "Boot and Shoe Manufacturer",
    "ladies school": "Ladies School",
    "dress maker": "Dress Maker",
    "furniture broker": "Furniture Broker",
    "matron": "Matron",
    "master": "Master",
    "drapers": "Drapers",
    "shipowner": "Shipowner",
    "grocer and beer retailer": "Grocer and Beer Retailer",
    "hair dresser": "Hair Dresser",
    "marine store dealer": "Marine Store Dealer",
    "surveyor": "Surveyor",
    "boat builder": "Boat Builder",
    "mariner": "Mariner",
    "wine and spirit merchant": "Wine and Spirit Merchant",
    "toy dealer": "Toy Dealer",
    "tobacconist": "Tobacconist",
    "eating house": "Eating House",
    "proprietors": "Proprietors",
    "secretary": "Secretary",
    "bus conductor": "Bus Conductor",
    "shipbrokers, etc.": "Shipbrokers, Etc.",
    "police": "Police",
    "whlwgt": "Wheelwright",
    "labour'r": "Labourer",
    "coal and pitwood merchants": "Coal and Pitwood Merchants",
    "fruiterer and fishmonger": "Fruiterer and Fishmonger",
    "drapers, milliners, fancy warehousemen, and house furnishers": "Drapers, Milliners, Fancy Warehousemen, and House Furnishers",
    "tailors": "Tailors",
    "fruiterer": "Fruiterer",
    "undertakers": "Undertakers",
    "pork butcher": "Pork Butcher",
    "coal merchant": "Coal Merchant",
    "photographic artist": "Photographic Artist",
    "herbalist": "Herbalist",
    "dyer": "Dyer",
    "haulier": "Haulier",
    "earthenware dealer": "Earthenware Dealer",
    "wharf foreman": "Wharf Foreman",
    "tidewaiter": "Tidewaiter",
    "policeman": "Policeman",
    "painter, plumber and glazier": "Painter, Plumber and Glazier",
    "manufacturer": "Manufacturer",
    "upholsteress": "Upholsteress",
    "hosier": "Hosier",
    "stone mason": "Stone Mason",
    "whitesmith": "Whitesmith",
    "school master": "School Master",
    "watch maker": "Watch Maker",
    "coach builders": "Coach Builders",
    "ship owner": "Ship Owner",
    "dress and straw bonnet maker": "Dress and Straw Bonnet Maker",
    "milliner and dress maker": "Milliner and Dress Maker",
    "hat manufacturer": "Hat Manufacturer",
    "post office tavern": "Post Office Tavern",
    "pipe maker": "Pipe Maker",
    "pipe fitter": "Pipe Fitter",
    "sanitary engineer": "Sanitary Engineer",
    "marine engineer": "Marine Engineer",
    "moulder": "Moulder",
    "engineers": "Engineers",
    "timber merchants": "Timber Merchants",
    "ironworker": "Ironworker",
    "trav": "Traveller",
    "incorporated account's": "Incorporated Accountants",
    "coal exporters": "Coal Exporters",
    "wagon owners": "Wagon Owners",
    "coachman": "Coachman",
    "sweep": "Sweep",
    "cab and carriage proprietors": "Cab and Carriage Proprietors",
    "carpenter and builder": "Carpenter and Builder",
    "analyst": "Analyst",
    "engineer, &c.": "Engineer",
    "gardener": "Gardener",
    "confectioner and baker": "Confectioner and Baker",
    "engineer & general smith": "Engineer & General Smith",
    "bookseller and stationer": "Bookseller and Stationer",
    "stationer and tobacconist": "Stationer and Tobacconist",
    "umbrella maker": "Umbrella Maker",
    "solicitors": "Solicitors",
    "watchmaker": "Watchmaker",
    "lodging house": "Lodging House",
    "tripe dresser": "Tripe Dresser",
    "photographer": "Photographer",
    "dairyman": "Dairyman",
    "cattle dealer": "Cattle Dealer",
    "stationer": "Stationer",
    "shipbroker": "Shipbroker",
    "coal dealer": "Coal Dealer",
    "grocer and provision dealer": "Grocer and Provision Dealer",
    "grocer and tallow chandler": "Grocer and Tallow Chandler",
    "water bailiff": "Water Bailiff",
    "g.w.r. foreman": "G.W.R. Foreman",
    "clerk of wks": "Clerk of Works",
    "iron and oil merchants": "Iron and Oil Merchants",
    "rev.": "Reverend",
    "fried fish shop": "Fried Fish Shop",
    "newsagent and wholesale and retail tobacconist": "Newsagent and Wholesale and Retail Tobacconist",
    "ready-made clothing": "Ready-made Clothing",
    "fruit and potato merchant": "Fruit and Potato Merchant",
    "iron and steel merchant": "Iron and Steel Merchant",
    "shop manager": "Shop Manager",
    "draper &c": "Draper",
    "water man": "Water Man",
    "great western railway guard": "Great Western Railway Guard",
    "bank manager": "Bank Manager",
    "ship breaker": "Ship Breaker",
    "fruit salesman": "Fruit Salesman",
    "fnceman": "Furnaceman",
    "gaswrkr": "Gasworker",
    "bundler": "Bundler",
    "lodging h": "Lodging House",
    "wagon exm": "Wagon Examiner",
    "rly clk": "Railway Clerk",
    "bklyr": "Bricklayer",
    "ironwrk": "Ironworker",
    "ale and porter dealer": "Ale and Porter Dealer",
    "malster": "Maltster",
    "g.w.r. guard": "G.W.R. Guard",
    "corn seed and forage dealer": "Corn Seed and Forage Dealer",
    "flour and provision merchants": "Flour and Provision Merchants",
    "undertakers and carriage proprietors": "Undertakers and Carriage Proprietors",
    "accountants and auditors": "Accountants and Auditors",
    "egg and fish merchant": "Egg and Fish Merchant",
    "monmouthshire and south wales supply stores": "Monmouthshire and South Wales Supply Stores",
    "stock and share broker": "Stock and Share Broker",
    "timber float": "Timber Float",
    "laborer": "Labourer",
    "music and fancy goods warehouse": "Music and Fancy Goods Warehouse",
    "dock foundry": "Dock Foundry",
    "french teacher": "French Teacher",
    "grocer and plasterer": "Grocer and Plasterer",
    "draper and outfitter": "Draper and Outfitter",
    "grocer & sundries": "Grocer & Sundries",
    "steelwkr": "Steelworker",
    "p.o.": "P.O.",
    "chaffeur": "Chauffeur",
    "furnace man": "Furnace Man",
    "warehouse man": "Warehouse Man",
    "wiredrawer": "Wire Drawer",
    "wagon repr": "Wagon Repairer",
    "m.d.": "M.D.",
    "ironwr": "Ironworker",
    "enginedriver": "Engine Driver",
    "gen. dealer": "General Dealer",
    "clk": "Clerk",
    "accountnt": "Accountant",
    "hmc": "H.M.C.",
    "crane dr": "Crane Driver",
    "coachbldr": "Coachbuilder",
    "elec engineer": "Electrical Engineer",
    "builder and contractor": "Builder and Contractor",
    "assistnt": "Assistant",
    "gen dealer": "General Dealer",
    "brklayer": "Bricklayer",
    "mtr driver": "Motor Driver",
    "account": "Accountant",
    "solicitr": "Solicitor",
    "shipchandlers and bonded store merchants": "Shipchandlers and Bonded Store Merchants",
    "fancy repository and newsagent": "Fancy Repository and Newsagent",
    "tobacc": "Tobacconist",
    "solicitor and commissioner for oaths": "Solicitor and Commissioner for Oaths",
    "civil and mining engineers": "Civil and Mining Engineers",
    "carputr": "Carpenter",
    "confectioner and pastrycook": "Confectioner and Pastrycook",
    "iron and oil merchant": "Iron and Oil Merchant",
    "refreshmts": "Refreshments",
    "draper's assistant": "Draper's Assistant",
    "guard, brecon & merthyr railway": "Guard, Brecon & Merthyr Railway",
    "shop assist.": "Shop Assistant",
    "jp": "J.P.",
    "motor mech": "Motor Mechanic",
    "fuelwkr": "Fuelworker",
    "loco. driver": "Locomotive Driver",
    "timber measurer's office": "Timber Measurer's Office",
    "g.w.r. enquiry office": "G.W.R. Enquiry Office",
    "sail and waterproof cover manufacturer": "Sail and Waterproof Cover Manufacturer",
    "tel. clerk": "Telephone Clerk",
    "tel clerk": "Telephone Clerk",
    "tel. fitter": "Telephone Fitter",
    "tel. engineer": "Telephone Engineer",
    "tel. engn'r": "Telephone Engineer",
    "tel inspector": "Telephone Inspector",
    "lab": "Labourer",
    "ptr": "Painter",
    "dr.": "Doctor",
    "gcr": "Grocer",
    "mar": "Mariner",
    "ce": "Civil Engineer",
    "wid": "Widow",
    "mrc": "Merchant",
    "trm": "Coal Trimmer",
    "mec": "Mechanic",
    "nse": "Nurse",
    "grd": "Guard",
    "inn": "Innkeeper",
    "geo. foreman": "General Foreman",
    "surgeon, daily from 4 to 5": "Surgeon",
    "surgeon—daily from 4 to 5": "Surgeon",
    "wheelwgt": "Wheelwright",
    "shoemakr": "Shoemaker",
    "factoryhand": "Factory Hand",
    "temp agent": "Temperance Agent",
    "wdw": "Widow",
    "ironmongr": "Ironmonger",
    "engineer driver": "Engine Driver",
    "telephone rpr": "Telephone Repairer",
    "tel. inspetr": "Telephone Inspector",
    "tel. wireman": "Telephone Wireman",
    "tel.lineman": "Telephone Lineman",
    "painter &c": "Painter",
    "fitter": "Fitter",
    "brewers and wine merchants": "Brewers and Wine Merchants",
    "confectner": "Confectioner",
    "wtchman": "Watchman",
    "ærated water manufacturers": "Aerated Water Manufacturers",
    "custom's officer": "Custom's Officer",
    "ironmgr": "Ironmonger",
    "railway por": "Railway Porter",
    "ladies' and children's outfitter": "Ladies' and Children's Outfitter",
    "tailor hosier and hatter": "Tailor Hosier and Hatter",
    "porter": "Porter",
    "iron and brass founders": "Iron and Brass Founders",
    "waterwks": "Waterworks",
    "surgeon dent": "Surgeon Dentist",
    "jewellery & catholic repository": "Jewellery & Catholic Repository",
    "pilot'sman": "Pilot's Man",
    "shipwrights and boat builders": "Shipwrights and Boat Builders",
    "builder's shop": "Builder's Shop",
    "basket maker and toy dealer": "Basket Maker and Toy Dealer",
    "stationer branch post office": "Stationer Branch Post Office",
    "china and glass merchant": "China and Glass Merchant",
    "pill wagon wks": "Pill Wagon Works",
    "shipbroker": "Shipbroker",
    "ærated water manufacturer": "Aerated Water Manufacturer",
    "coal hoists (9)": "Coal Hoists",
    "stationer, post office": "Stationer, Post Office",
    "r'ly inspector": "Railway Inspector",
    "timber berths": "Timber Berths",
    "insprtr": "Inspector",
    "beer rtlr": "Beer Retailer",
    "ironfoundr": "Ironfounder",
    "wheelwght": "Wheelwright",
    "bank clk": "Bank Clerk",
    "car inspector": "Car Inspector",
    "custom officer": "Custom Officer",
    "sewerman": "Sewerman",
    "dyers & cleaners": "Dyers & Cleaners",
    "iron worker.": "Iron Worker",
    "tinwkr": "Tinworker",
    "electrcn": "Electrician",
    "works manager": "Works Manager",
    "tchr": "Teacher",
    "builder & venetian blind manufacturer": "Builder & Venetian Blind Manufacturer",
    "shipchandlr": "Shipchandler",
    "coal tippr": "Coal Tipper",
    "monumental and architectural stoneworker": "Monumental and Architectural Stoneworker",
    "ship cpr": "Ship Carpenter",
    "boiler maker.": "Boiler Maker",
    "ticket col.": "Ticket Collector",
    "corn mercts": "Corn Merchants",
    "bookbindr": "Bookbinder",
    "wheelrt": "Wheelwright",
    "water wks": "Water Works",
    "fancy repos": "Fancy Repository",
    "custom's offi": "Custom's Officer",
    "ship brkr": "Ship Broker",
    "grocer, &c": "Grocer",
    "stay maker": "Stay Maker",
    "tavern & public house": "Tavern & Public House",
    "plumber &c": "Plumber",
    "hatter &c": "Hatter",
    "dredger man": "Dredger Man",
    "hammer man": "Hammer Man",
    "sewer man": "Sewer Man",
    "chemist & druggist": "Chemist & Druggist",
    "hosier &c": "Hosier",
    "dock gate man": "Dock Gate Man",
    "time keeper": "Time Keeper",
    "taxi owner": "Taxi Owner",
    "plast'er": "Plasterer",
    "mechic": "Mechanic",
    "prof music": "Professor of Music",
    "timber and bark merchants": "Timber and Bark Merchants",
    "assist'nt": "Assistant",
    "inland rev.": "Inland Revenue",
    "kiln settr": "Kiln Setter",
    "smith's shop": "Smith's Shop",
    "i.w.": "Ironworker",
    "i. w.": "Ironworker",
    "i.w": "Ironworker",
    "i. w": "Ironworker",
    "mosaic wk": "Mosaic Worker",
    "col. of cus.": "Collector of Customs",
    "inland rev": "Inland Revenue",
    "mnsic teacher": "Music Teacher",
    "stlwkr": "Steelworker",
    "labrer": "Labourer",
    "jabr.": "Labourer",
    "carp'r.": "Carpenter",
    "(presbytn).": "Presbyterian",
    "basktmk": "Basketmaker",
    "ladies sch": "Ladies' School",
    "outfitters & pawnbrokrs": "Outfitters & Pawnbrokers",
    "c.e.": "Civil Engineer",
    "master marnr": "Master Mariner",
    "ironfdr": "Ironfounder",
    "boilermakr": "Boilermaker",
    "dk. police": "Dock Police",
    "pattern makrs": "Pattern Makers",
    "coachsmth": "Coachsmith",
    "ins. broker": "Insurance Broker",
    "draughtsmn": "Draughtsman",
    "bottle blwr": "Bottle Blower",
    "bot. blwr": "Bottle Blower",
    "rwly. clerk": "Railway Clerk",
    "harness mkr": "Harness Maker",
    "printrs cutter": "Printers Cutter",
    "dk gate formn": "Dock Gate Foreman",
    "eng. fitter": "Engine Fitter",
    "ins. supt": "Insurance Superintendent",
    "insur. supt.": "Insurance Superintendent",
    "brattice cloth mkr": "Brattice Cloth Maker",
    "cabinetmkr": "Cabinetmaker",
    "asst. overseer": "Assistant Overseer",
    "hay & corn mr.": "Hay & Corn Merchant",
    "tobcanist": "Tobacconist",
    "tea mer.": "Tea Merchant",
    "confectner & stationer": "Confectioner & Stationer",
    "general carrier & mortar mercht": "General Carrier & Mortar Merchant",
    "bootmkr": "Bootmaker",
    "colliery agt. & pitwood merchant": "Colliery Agent & Pitwood Merchant",
    "steam ship ownrs": "Steam Ship Owners",
    "hay merch": "Hay Merchant",
    "sheetworkr": "Sheetworker",
    "gds grd": "Goods Guard",
    "brwyhnd": "Brewery Hand",
    "brewry hand": "Brewery Hand",
    "warehsemn": "Warehouseman",
    "bottlemkr": "Bottlemaker",
    "wardrobe dlr": "Wardrobe Dealer",
    "fancy dir": "Fancy Dealer",
    "auctionr": "Auctioneer",
    "twine mercht": "Twine Merchant",
    "house furnishr": "House Furnisher",
    "sculptor & bldr": "Sculptor & Builder",
    "insp. g.w.r.": "Inspector G.W.R.",
    "bridge carpentr": "Bridge Carpenter",
    "butchr": "Butcher",
    "cycle repr": "Cycle Repairer",
    "costermonger": "Costermonger",
    "manager.": "Manager",
    "painters, &c.": "Painters",
}

COMMON_FORE = {
    "william", "wm.", "john", "jno.", "thomas", "thos.", "george", "geo.",
    "james", "jas.", "henry", "hy.", "charles", "chas.", "edward", "edwd.",
    "samuel", "saml.", "richard", "richd.", "robert", "robt.", "joseph", "jos.",
    "david", "daniel", "alfred", "arthur", "albert", "frederick", "fredk.",
    "walter", "ernest", "frank", "harry", "edwin", "herbert", "benjamin",
    "stephen", "evan", "morgan", "elizabeth", "mary", "ann", "sarah", "jane",
    "margaret", "ellen", "hannah", "harriet", "alice", "emma", "louisa", "eliza",
}
NON_SURNAME_WORDS = {
    "builder", "grocer", "tailor", "butcher", "baker", "painter", "plumber",
    "carpenter", "labourer", "clerk", "moulder", "shunter", "fitter", "driver",
    "mason", "joiner", "carter", "haulier", "seaman", "mariner", "pilot",
    "rigger", "trimmer", "porter", "guard", "signalman", "platelayer", "caretaker",
    "secretary", "manager", "agent", "inspector", "constable", "policeman",
    "teacher", "nurse", "widow", "spinster", "gentleman", "private", "void",
    "empty", "engineer", "mechanic", "blacksmith", "shoemaker", "bootmaker",
    "draper", "chemist", "ironmonger", "tobacconist", "confectioner", "fruiterer",
    "greengrocer", "fishmonger", "newsagent", "stationer", "printer", "saddler",
    "cooper", "wheelwright", "watchmaker", "upholsterer", "gardener", "milkman",
    "dairyman", "sawyer", "bricklayer", "plasterer", "slater", "glazier",
    "shipwright", "stevedore", "hobbler", "puddler", "striker", "roller",
    "furnaceman", "boilermaker", "ironworker", "steelworker", "machinist",
    "electrician", "fireman", "stoker", "craneman", "hoistman", "weighman",
    "checker", "timekeeper", "warehouseman", "storekeeper", "packer", "hawker",
    "cabman", "coachman", "ostler", "cellarman", "laundress", "charwoman",
    "dressmaker", "milliner", "tailoress", "hairdresser", "solicitor", "surgeon",
    "accountant", "traveller", "collector", "auctioneer", "undertaker",
    "pawnbroker", "herbalist", "farrier", "currier", "tanner", "maltster",
    "coppersmith", "millwright", "patternmaker", "shearer", "rivetter",
    "annealer", "doubler", "pickler", "scaler", "tipper", "donkeyman",
    "wharfinger", "lighterman", "boatman", "waterman", "sailmaker", "ropemaker",
    "shipbroker", "contractor", "contractr", "merchant", "dealer", "broker",
    "artist", "musician", "photographer", "journalist", "schoolmaster",
    "assistant", "foreman", "steward", "postman", "waiter", "cook",
    "shopkeeper", "victualler", "chandler", "poulterer", "outfitter", "hosier",
    "hatter", "florist", "cyclist", "barber", "brazier", "tinman", "tinsmith",
    "decorator", "weaver", "dyer", "miller", "brewer", "turner", "carver",
    "gilder", "engraver", "optician", "dentist", "veterinary", "apothecary",
    "midwife", "matron", "minister", "curate", "vicar", "rector", "priest",
    "pastor", "clergyman", "captain", "major", "colonel", "lieutenant",
    "sergeant", "corporal", "superintendent", "surveyor", "architect",
    "draughtsman", "bailiff", "registrar", "overseer", "verger", "sexton",
    "watchman", "gatekeeper", "lockkeeper", "bridgeman", "pointsman", "ganger",
    "conductor", "motorman", "chauffeur", "groom", "carman", "drayman",
    "vanman", "stableman", "herdsman", "shepherd", "farmer", "yeoman",
    "cottager", "lodger", "pensioner", "annuitant", "independent", "scholar",
    "student", "apprentice", "servant", "housekeeper", "maid", "valet",
    "butler", "footman", "page", "governess", "companion", "do", "ditto",
    "ltd", "co", "son", "sons", "bros", "brothers", "jun", "sen", "junr",
    "senr", "esq", "mrs", "miss", "mr", "rev", "dr", "sir", "bart",
    "cottage", "house", "villa", "lodge", "hall", "chambers", "buildings",
    "flats", "apartments", "shop", "stores", "office", "offices", "works",
    "yard", "wharf", "quay", "dock", "mill", "foundry", "brewery", "bakery",
    "dairy", "laundry", "hotel", "inn", "tavern", "vaults", "club", "school",
    "chapel", "church", "mission", "institute", "hospital", "infirmary",
    "dispensary", "surgery", "bank", "exchange", "customs", "police", "fire",
    "post", "telegraph", "telephone", "railway", "station", "depot", "garage",
    "stables", "garden", "gardens", "nursery", "allotments", "park", "cemetery",
    "esquire", "gent", "clergy", "reverend", "retd", "retired", "warehouse",
    "workshop", "workman", "plater", "riveter", "caulker", "smith", "wright",
    "maker", "setter", "cutter", "finisher", "dresser", "cleaner", "sweeper",
    "sorter", "loader", "unloader", "carrier", "hauler", "teetotal", "temperance",
    "billiard", "theatre", "cinema", "studio", "druggist", "bookseller",
    "opticians", "shipbrokers", "shipowners", "merchants", "trustees",
    "committee", "commissioners", "guardians", "corporation", "council",
    "board", "union", "society", "association", "company", "limited",
    "pumping", "substation", "transformer", "pavilion", "museum", "library",
    "rest", "home", "homes", "almshouses", "orphanage", "convent", "abbey",
    "rectory", "vicarage", "manse", "parsonage", "presbytery", "pottery",
    "keeper", "proprietors", "photographers", "solicitors", "shipwrights",
}

FORE_BLDG_RE = re.compile(
    r"^(?:(?:Mrs\.?|Mr\.?|Miss|Rev\.?|Dr\.?)\s+[A-Z].*|"
    r"(?:William|Wm\.?|John|Jno\.?|Thomas|Thos\.?|George|Geo\.?|Charles|Chas\.?|James|Jas\.?|Henry|Hy\.?|Edward|Edwd\.?|Richard|Richd\.?|Robert|Robt\.?|Joseph|Jos\.?|Samuel|Saml\.?|Benjamin|Benj\.?|Frederick|Fredk\.?|Alfred|Arthur|Albert|Herbert|Walter|David|Daniel|Stephen|Ernest|Frank|Harry|Edwin|Hubert|Reginald|Sidney|Harold|Percy|Stanley|Evan|Morgan|Elizabeth|Mary|Ann|Sarah|Jane|Susan|Caroline|Margaret|Ellen|Hannah|Harriet|Alice|Emma|Louisa|Eliza)(?:\s+[A-Z]\.?){0,2})$"
)
BLDG_SUFFIX_RE = re.compile(
    r"\b(?:house|cottage|cottages|villa|villas|lodge|hall|chambers|buildings|flats|apartments|terrace|place|court|yard|wharf|hotel|inn|tavern|school|chapel|church|works|mill|office|offices|shop|stores|farm|manor|abbey|rectory|vicarage|st\.?)\b",
    re.I,
)

PACKED_FIRM_RE = re.compile(
    r"(&|\band\b|\bco\.?\b|\bltd\.?\b|\bbros\.?\b|\bson\b|\bsons\b|\bcompany\b|\bsociety\b|\bassociation\b|\bbank\b|\bworks\b|\bschool\b|\bchurch\b|\bchapel\b|\bhotel\b|\binn\b|\btavern\b|\bstores\b|\bhall\b|\bclub\b|\bdepot\b|\boffice\b|\bhere is\b|\bapartments\b|\bbuilding\b|\bhouse\b|\bcottage\b|\bvilla\b)",
    re.I,
)
PACKED_NAME_RE = re.compile(
    r"^([A-Z][a-z'\-]+)\s+("
    r"(?:Mrs\.?|Mr\.?|Miss|Rev\.?|Dr\.?)\s+.*|"
    r"(?:William|Wm\.?|John|Jno\.?|Thomas|Thos\.?|George|Geo\.?|Charles|Chas\.?|James|Jas\.?|Henry|Hy\.?|Edward|Edwd\.?|Richard|Richd\.?|Robert|Robt\.?|Joseph|Jos\.?|Samuel|Saml\.?|Benjamin|Benj\.?|Frederick|Fredk\.?|Alfred|Arthur|Albert|Herbert|Walter|David|Daniel|Stephen|Ernest|Frank|Harry|Edwin|Hubert|Reginald|Sidney|Harold|Percy|Stanley|Evan|Morgan|Clement|Elizabeth|Mary|Ann|Sarah|Jane|Susan|Caroline|Margaret|Ellen|Hannah|Harriet|Alice|Emma|Louisa|Eliza|Clara|Emily|Charlotte|Catherine|Lena|Minnie|Matilda|Nancy|Amelia|Thirza|Jemima)\b.*"
    r")$"
)


HO_RE = re.compile(
    r"\b([A-Za-z'\-]+)([\s\-])ho\.?(?![A-Za-z])",
    re.I,
)
HSE_RE = re.compile(r"\bhse\.?(?![A-Za-z])", re.I)
EDGE_DASH_TRAIL_RE = re.compile(r"(?:^|\s)[-\u2013\u2014]+$")
EDGE_DASH_LEAD_RE = re.compile(r"^[-\u2013\u2014]+(?:\s+|$)")


def strip_edge_dashes(val: str) -> str:
    s = EDGE_DASH_TRAIL_RE.sub("", val.strip())
    s = EDGE_DASH_LEAD_RE.sub("", s)
    return s.strip()


JUNCTION_SUFFIX_MAP = {
    "st": "Street", "street": "Street",
    "rd": "Road", "road": "Road",
    "ln": "Lane", "lane": "Lane",
    "ter": "Terrace", "terr": "Terrace", "terrace": "Terrace",
    "pl": "Place", "place": "Place",
    "ct": "Court", "court": "Court",
    "cres": "Crescent", "crescent": "Crescent",
    "ave": "Avenue", "avenue": "Avenue",
    "sq": "Square", "square": "Square",
    "bldgs": "Buildings", "buildings": "Buildings",
    "pass": "Passage", "passage": "Passage",
    "pk": "Park", "park": "Park",
}
JUNCTION_HYPHEN_RE = re.compile(
    r"([A-Za-z'’]+)-("
    r"street|st\.?|road|rd\.?|lane|ln\.?|terrace|terr?\.?|place|pl\.?|court|ct\.?|"
    r"wharf|park|pk\.?|crescent|cres\.?|avenue|ave\.?|parade|square|sq\.?|hill|"
    r"row|walk|way|grove|buildings|bldgs\.?|bridge|yard|passage|pass\.?|alley|"
    r"close|view|rise|bank|green|cross|dock|quay|mews|villas"
    r")(?=\b|\s|[.,;\)\]]|$)",
    re.I,
)


def fix_junction_hyphens(val: str) -> str:
    if not re.search(r"\bhere\s+(?:is|are)\b", val, re.I):
        return val
    def _rep(m: re.Match[str]) -> str:
        suf = m.group(2).rstrip(".").lower()
        norm = JUNCTION_SUFFIX_MAP.get(suf, suf.capitalize())
        return f"{m.group(1)} {norm}"
    return JUNCTION_HYPHEN_RE.sub(_rep, val)


def fix_ho(val: str, col: str) -> str:
    new_val = HO_RE.sub(
        lambda m: m.group(0) if m.group(1).lower() == "westward" else f"{m.group(1)}{m.group(2)}House",
        val,
    )
    new_val = HSE_RE.sub("House", new_val)
    if col == "trade":
        new_val = re.sub(r"(?i)^ho\s+agent\b", "House Agent", new_val)
        new_val = re.sub(r"(?i)^ho\s+furnisher\b", "House Furnisher", new_val)
        new_val = re.sub(r"(?i)\bho,\s*Alteryn\b", "House, Alteryn", new_val)
    return new_val


_TYPO_OVERRIDES_PATH = Path(__file__).with_name("trade_typo_overrides.json")
if _TYPO_OVERRIDES_PATH.exists():
    import json as _json
    with open(_TYPO_OVERRIDES_PATH, encoding="utf-8") as _tf:
        for _k, _v in _json.load(_tf).items():
            EXACT_TRADE_OVERRIDES.setdefault(_k, _v)

_FULL_WORD_DOT_RE = re.compile(
    r"[a-z]{2,}(?:er|ers|or|ors|an|ist|ists|ant|ants|ent|ents|ry|se|op|ce|le|te|ck|th|nd|ing)\.$"
)
_AND_KEEP_PHRASES_RE = re.compile(r"\b(?:births\s+and\s+deaths|weights\s+and\s+measures|arts\s+and\s+crafts)\b", re.I)


def fix_trade(trade: str) -> str:
    t = trade.strip()
    if t.lower() in EXACT_TRADE_OVERRIDES:
        return EXACT_TRADE_OVERRIDES[t.lower()]
    # Strip "(j) " (journeyman) prefix
    m_j = re.match(r"^\(j\)\s+(.+)$", t, re.I)
    if m_j:
        t = m_j.group(1).strip()
        if t and t[0].islower():
            t = t[0].upper() + t[1:]
    for pat, rep in REPLACEMENTS:
        t = pat.sub(rep, t)
    # Generalized abbreviation & stem expansions
    t = re.sub(r"\b(?:inspctr|insprtr)\b", "Inspector", t, flags=re.I)
    t = re.sub(r"\b(?:condctr|conductr)\b", "Conductor", t, flags=re.I)
    t = re.sub(r"\bstlwrkr\b", "Steelworker", t, flags=re.I)
    t = re.sub(r"\birwkr\b", "Ironworker", t, flags=re.I)
    t = re.sub(r"\bgswkr\b", "Gasworker", t, flags=re.I)
    t = re.sub(r"\bblcksmth\b", "Blacksmith", t, flags=re.I)
    t = re.sub(r"\b([A-Za-z]{3,})wrkr\b", lambda m: m.group(1) + "worker", t)
    t = re.sub(r"\b([A-Za-z]{3,})smth\b", lambda m: m.group(1) + "smith", t)
    t = re.sub(r"\bgen\.?\s+(?=[A-Za-z])", "General ", t, flags=re.I)
    t = re.sub(r"\bloco\.?\s+(?=(?:driver|foreman|fireman|sheds)\b)", "Locomotive ", t, flags=re.I)
    t = re.sub(r"\bsan\.?\s+(?=(?:inspector|engineer)\b)", "Sanitary ", t, flags=re.I)
    t = re.sub(r"\bcom\.?\s+(?=(?:traveller|agent|agents|tr'vl)\b)", "Commercial ", t, flags=re.I)
    t = re.sub(r"\bmar\.?\s+(?=(?:engineer|superintendent)\b)", "Marine ", t, flags=re.I)
    t = re.sub(r"\btele\.?\s+(?=(?:wireman|inspector|foreman|linesman|lineman)\b)", "Telegraph ", t, flags=re.I)
    t = re.sub(r"\bassistant\s+super\.?\b", "Assistant Superintendent", t, flags=re.I)
    t = re.sub(r"\bpolice-sgt\.?", "Police Sergeant", t, flags=re.I)
    _UNPUNCTUATED_MULTI = {
        "drapers milliners": "Drapers & Milliners",
        "fishmongers poulterers": "Fishmongers & Poulterers",
        "merchants shipbrokers": "Merchants & Shipbrokers",
        "fruiterers fishmongers": "Fruiterers & Fishmongers",
        "booksellers stationers printers": "Booksellers, Stationers & Printers",
        "ironmongers cutlers": "Ironmongers & Cutlers",
        "tailors clothiers": "Tailors & Clothiers",
        "drapers milliners mercers": "Drapers, Milliners & Mercers",
    }
    if t.lower() in _UNPUNCTUATED_MULTI:
        t = _UNPUNCTUATED_MULTI[t.lower()]
    # Strip trailing backslash, ", &c.", " &c", ", etc.", " etc" on multi-char trades
    t = t.rstrip("\\").strip()
    t = re.sub(r"(?<=[A-Za-z]{3})[,\s]+(?:&c|etc)\.?$", "", t, flags=re.I).strip()
    # Normalize ", &" -> " &" and missing spaces around "&" (e.g. "Booksellers&Stationers" -> "Booksellers & Stationers")
    t = re.sub(r",\s+&(?=\s+[A-Za-z])", " &", t)
    t = re.sub(r"(?<=[A-Za-z]{2})&(?=[A-Za-z]{2})", " & ", t)
    t = re.sub(r"(?<=[A-Za-z]{2})\s+&(?=[A-Za-z]{2})", " & ", t)
    t = re.sub(r"(?<=[A-Za-z]{2})&(?=\s+[A-Za-z]{2})", " &", t)
    # Strip trailing comma/semicolon and trailing period on full words (keep abbreviations like Confectr., G.P.O.)
    t = t.rstrip(",;").strip()
    if t.endswith(".") and _FULL_WORD_DOT_RE.search(t):
        t = t[:-1].strip()
    # Normalize " and " -> " & " (preserving set phrases like "Births and Deaths")
    if re.search(r"\s+and\s+", t, re.I) and not _AND_KEEP_PHRASES_RE.search(t):
        t = re.sub(r"\s+\band\b\s+", " & ", t, flags=re.I)
    t = re.sub(r"\s{2,}", " ", t).strip()
    if t.lower() in EXACT_TRADE_OVERRIDES:
        return EXACT_TRADE_OVERRIDES[t.lower()]
    return t


EXTRA_NON_SURNAME = {
    "customs", "vacant", "unbuilt", "building", "re-building", "rebuilding",
    "closed", "schoolroom", "continued", "unfinished", "watchhouse", "glaslyn",
    "penrhiw", "englefield", "wardrobes", "books", "toys", "chaplaincy",
}


COMMON_FORE_CLEAN = {x.rstrip(".") for x in COMMON_FORE}
UNAMBIGUOUS_FORE_SET = {
    "william", "wm", "thomas", "thos", "george", "geo", "henry", "hy",
    "charles", "chas", "edward", "edwd", "samuel", "saml", "richard", "richd",
    "robert", "robt", "joseph", "jos", "daniel", "alfred", "arthur", "albert",
    "frederick", "fredk", "walter", "ernest", "frank", "harry", "edwin",
    "herbert", "benjamin", "benj", "stephen", "elizabeth", "elizth", "mary",
    "ann", "sarah", "jane", "margaret", "ellen", "hannah", "harriet", "alice",
    "emma", "louisa", "eliza", "emily", "clara", "charlotte", "catherine",
    "mrs", "miss", "mr", "rev", "dr", "capt", "col", "maj", "sgt",
}
ALL_FORE_SET = UNAMBIGUOUS_FORE_SET | {
    "john", "jno", "james", "jas", "david", "evan", "morgan", "thomas",
    "owen", "lewis", "griffith", "howell", "rees", "hughes", "henry",
}
TITLE_REV_RE = re.compile(r"^(?:Mrs?\.?|Miss|Rev\.?|Dr\.?|Capt\.?|Col\.?|Maj\.?)(?:\s+.*)?$", re.I)
INITIALS_REV_RE = re.compile(r"^[A-Z]\.?(?:\s*[A-Z]\.?){0,3}$")


def build_known_surnames(path: Path) -> set[str]:
    counts: Counter[str] = Counter()
    with open(path, encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            s = (r.get("surname") or "").strip()
            if re.match(r"^[A-Z][a-z'\-]+$", s):
                counts[s.lower()] += 1
    return {k for k, v in counts.items() if v >= 3} - NON_SURNAME_WORDS - EXTRA_NON_SURNAME


_SAFE_SHIFTED_SURNAMES = {
    "williams", "davies", "evans", "morgan", "lewis", "phillips", "richards", "price", "jones",
    "jenkins", "morris", "roberts", "powell", "rees", "ellis", "matthews", "moore", "stevens",
    "oliver", "harris", "webb", "pearce", "stephens", "pritchard", "holman", "lovell", "edwards",
    "hazell", "owen", "willis", "newman", "bevan", "watson", "rosser", "walters", "frost",
    "poole", "dunn", "webber", "simmonds", "richardson", "grindle", "coombe", "parfitt",
    "parry", "allen", "groves", "stewart", "waters", "marsden", "joyce", "bennett", "bailey",
    "bond", "boshier", "brooks", "plummer", "mann", "gibbs", "vaughan", "gaskell", "creswell",
    "hale", "kerslake", "hughes", "thornton", "heard", "hayes", "pugsley", "christophers", "hancock",
}

_SHIFT_HOUSE_END_RE = re.compile(
    r"(?:\b(?:villa|vil|v|cottage|cot|cottages|house|hou-e|lodge|bank|mount|castle|hotel|tavern)\b\.?$|"
    r"^(?:the\s+(?:laurels|friars)|oak\s+view|st\.?\s+ia\s+vil|rosemont|bridgend\s+v|woodside\s+vil|"
    r"silverton\s+v|ivybank|fairfield|lynwood|acomb\s+hou-e|stanway\s+cot|redcliffe|sefton\s+villa|longfield))",
    re.I,
)

_SHIFT_FORE_TOKENS = {
    "mr", "mrs", "miss", "misses", "rev", "dr", "wm", "fanny", "david", "herbert",
    "titus", "togarmah", "john", "james", "william", "henry", "george", "thomas",
    "charles", "edward", "richard", "robert", "joseph", "samuel", "daniel", "alfred",
    "arthur", "albert", "ernest", "frank", "harry", "edwin", "elizabeth", "mary",
    "ann", "sarah", "jane", "margaret", "ellen", "julia", "jp",
}


def _is_shift_forename(s: str) -> bool:
    s = s.strip()
    if not s:
        return False
    if re.match(r"^(?:[A-Z]\.?\s*){1,4}$", s):
        return True
    toks = [t.strip(".,").lower() for t in s.split()]
    return bool(toks) and all(t in _SHIFT_FORE_TOKENS or re.match(r"^[a-z]$", t) for t in toks)


def _expand_house_abbrev(val: str) -> str:
    val = re.sub(r"\bhou-e$", "House", val.strip(), flags=re.I)
    val = re.sub(r"\b(?:vil|v)\.?$", "Villa", val, flags=re.I)
    val = re.sub(r"\bcot\.?$", "Cottage", val, flags=re.I)
    return val


MANUAL_HOUSE_MAP = {
    "breithorn": "Breithorn",
    "cheltenham house": "Cheltenham House",
    "hailes": "Hailes",
    "laurel crest": "Laurel Crest",
    "sunbury": "Sunbury",
    "the woodlands": "The Woodlands",
    "bellevue": "Bellevue",
    "cambria cottages": "Cambria Cottages",
    "claremont villa": "Claremont Villa",
    "ham house": "Ham House",
    "hughendon": "Hughendon",
    "lliswerry frm": "Lliswerry Farm",
    "terrace end house": "Terrace End House",
    "the lindens": "The Lindens",
    "thistle cottage": "Thistle Cottage",
    "whitefield": "Whitefield",
    "wrington villa": "Wrington Villa",
    "brynbyfrid": "Brynhyfryd",
    "brynhyfrid": "Brynhyfryd",
    "harvey": "Harvey",
    "walden": "Walden",
    "glentworth": "Glentworth",
    "rosehill": "Rosehill",
    "trelawney": "Trelawney",
    "ellesmere": "Ellesmere",
    "highfield": "Highfield",
    "pentwyn": "Pentwyn",
    "penrhyn": "Penrhyn",
    "rothesay": "Rothesay",
    "parkfield": "Parkfield",
    "shirley": "Shirley",
    "kinross": "Kinross",
    "melrose": "Melrose",
    "brynderwen": "Brynderwen",
    "preswylfa": "Preswylfa",
    "montrose": "Montrose",
    "brookfield": "Brookfield",
    "criccieth": "Criccieth",
    "arfryn": "Arfryn",
    "augustus": "Augustus",
    "brynteg": "Brynteg",
    "claremont": "Claremont",
    "donnington": "Donnington",
    "ellerslie": "Ellerslie",
    "glendower": "Glendower",
    "grosvenor": "Grosvenor",
    "hillcrest": "Hillcrest",
    "hillside": "Hillside",
    "marsden": "Marsden",
    "melville": "Melville",
    "mossbank": "Mossbank",
    "norwood": "Norwood",
    "pemberton": "Pemberton",
    "rosemont": "Rosemont",
    "sherwood": "Sherwood",
    "st. kilda": "St. Kilda",
    "sydenham": "Sydenham",
    "wenvoe": "Wenvoe",
    "westfield": "Westfield",
    "silverthorne": "Silverthorne",
    "liddington": "Liddington",
    "rosendale": "Rosendale",
    "st. arvans": "St. Arvans",
    "athende": "Athende",
    "brightholm": "Brightholm",
    "bryncliffe": "Bryncliffe",
    "brynglas": "Brynglas",
    "christchurch": "Christchurch",
    "dan y rhiw": "Dan y Rhiw",
    "egremont": "Egremont",
    "elston": "Elston",
    "euvoclydon": "Euvoclydon",
    "fernside": "Fernside",
    "frwd vale": "Frwd Vale",
    "glan y don": "Glan y Don",
    "glan y gwsg": "Glan y Gwsg",
    "glensherog": "Glensherog",
    "hilston": "Hilston",
    "inglewood": "Inglewood",
    "kelvin side": "Kelvin Side",
    "kings acre": "Kings Acre",
    "kings lynn": "Kings Lynn",
    "lindesfarne": "Lindesfarne",
    "llan panteg": "Llan Panteg",
    "parkhurst": "Parkhurst",
    "redcliflte": "Redcliffe",
    "southfield": "Southfield",
    "st. arvan": "St. Arvan",
    "st. aubin house": "St. Aubin House",
    "st. dunstans": "St. Dunstans",
    "st. ives": "St. Ives",
    "st. ivins": "St. Ivins",
    "st. julians lodge": "St. Julians Lodge",
    "st. maur": "St. Maur",
    "st. monton": "St. Monton",
    "st. paul's vicarage": "St. Paul's Vicarage",
    "stadden": "Stadden",
    "tregon well": "Tregonwell",
    "tremena": "Tremena",
    "trevella": "Trevella",
    "ty cefn": "Ty Cefn",
    "woodboro": "Woodboro",
    "berrill": "Berrill",
    "gastrell": "Gastrell",
    "gate cottage": "Gate Cottage",
    "lawson": "Lawson",
    "montpellier": "Montpellier",
    "oakey": "Oakey",
    "somerton": "Somerton",
    "alcombe": "Alcombe",
    "alfryn": "Alfryn",
    "arenzano": "Arenzano",
    "caerews": "Caerews",
    "ermine": "Ermine",
    "eshowe": "Eshowe",
    "glasfryn": "Glasfryn",
    "glyncaerau": "Glyncaerau",
    "hellon": "Hellon",
    "islington": "Islington",
    "kewstoke": "Kewstoke",
    "llwyn on": "Llwyn On",
    "morthoe.": "Morthoe",
    "morthoe": "Morthoe",
    "pen y graig": "Pen y Graig",
    "pen y lan.": "Pen y Lan",
    "pen y lan": "Pen y Lan",
    "silverdene": "Silverdene",
    "st deniols": "St. Deniols",
    "st. helier": "St. Helier",
    "st. heliers": "St. Heliers",
    "st. raphaels": "St. Raphaels",
    "tressi11ian": "Tressillian",
    "tressillian": "Tressillian",
    "uskview": "Uskview",
    "coed pant": "Coed Pant",
    "penhriw": "Penhriw",
    "st. gwynlliw": "St. Gwynlliw",
    "ynys mon": "Ynys Mon",
    "kenliworth": "Kenilworth",
    "bron y gaer": "Bron y Gaer",
    "st. woolos house": "St. Woolos House",
    "beechcroft": "Beechcroft",
    "stanhope": "Stanhope",
    "glenwood": "Glenwood",
    "st. johns lodge": "St. Johns Lodge",
    "st. hilliers": "St. Hilliers",
    "langfield": "Langfield",
    "hillthorpe": "Hillthorpe",
    "bryn y mor": "Bryn y Mor",
    "hartbury": "Hartbury",
    "lyncombe": "Lyncombe",
    "sharnbrok": "Sharnbrook",
    "st. clears": "St. Clears",
    "rayleigh.": "Rayleigh",
    "rayleigh": "Rayleigh",
    "bryn eglwys": "Bryn Eglwys",
    "brock hurst": "Brockhurst",
    "broadbent farm": "Broadbent Farm",
    "foresters arms.": "Foresters Arms",
    "foresters arms": "Foresters Arms",
    "clivedn": "Cliveden",
    "brynawel": "Brynawel",
    "troed y rhiw": "Troed y Rhiw",
    "inkerman": "Inkerman",
}


def build_known_buildings(path: Path, known_surnames: set[str]) -> set[str]:
    bldg_counts: Counter[str] = Counter()
    trade_counts: Counter[str] = Counter()
    with open(path, encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            b = (r.get("building_name") or "").strip()
            t = (r.get("trade") or "").strip()
            if b and re.match(r"^[A-Z][A-Za-z'\-\s]{3,}$", b) and len(b.split()) <= 3:
                bldg_counts[b.lower()] += 1
            if t:
                trade_counts[t.lower()] += 1
    bad = {
        "void", "empty", "private", "surgeon", "builders", "limited", "ltd",
        "house", "house in apartments", "cardiff", "newport", "bristol",
        "london", "stow hill", "commercial street",
    }
    return {
        k for k, v in bldg_counts.items()
        if v >= 2
        and v >= trade_counts[k]
        and k not in bad
        and k not in known_surnames
        and not re.search(r"(?:ers|ors|ists|man|men|maker|smith|wright|keeper|dealer|agent|clerk|limited|street|road|hill)$", k)
    }


def build_street_name_pairs(path: Path) -> dict[str, set[tuple[str, str]]]:
    pairs: dict[str, set[tuple[str, str]]] = defaultdict(set)
    with open(path, encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            st = (r.get("street") or "").strip()
            s = (r.get("surname") or "").strip()
            fo = (r.get("forename") or "").strip()
            if st and s and fo:
                pairs[st].add((s.lower(), fo.split()[0].lower().rstrip(".")))
    return pairs


def looks_like_fore(other: str) -> bool:
    if PACKED_FIRM_RE.search(other):
        return False
    if TITLE_REV_RE.match(other):
        return True
    if INITIALS_REV_RE.match(other):
        return True
    parts = other.split()
    if len(parts) == 1 and re.match(r"^[A-Z][a-z'\-]+$", other):
        return True
    if parts and parts[0].lower().rstrip(".") in COMMON_FORE_CLEAN:
        return True
    return False


FORENAME_ABBREV_MAP = {
    "geo": "George",
    "chas": "Charles",
    "wm": "William",
    "hy": "Henry",
    "thos": "Thomas",
    "jas": "James",
    "saml": "Samuel",
    "benj": "Benjamin",
    "robt": "Robert",
    "jos": "Joseph",
    "fredk": "Frederick",
    "elizth": "Elizabeth",
    "danl": "Daniel",
    "nathl": "Nathaniel",
    "alexr": "Alexander",
    "steph": "Stephen",
    "christr": "Christopher",
    "michl": "Michael",
    "patk": "Patrick",
    "margt": "Margaret",
    "cath": "Catherine",
    "edwd": "Edward",
    "ed": "Edward",
    "richd": "Richard",
    "jno": "John",
    "jn": "John",
    "dd": "David",
}

_FORENAME_ABBREV_RE = re.compile(
    r"^(Geo|CHas|Chas|Wm|Hy|Thos|Jas|Saml|Edwd|Ed|Richd|Jno|Jn|Dd)\.?$",
    re.I,
)
_LEADING_FORENAME_TRADE_RE = re.compile(
    r"^(Geo\.?,?|CHas\.?,?|Chas\.?,?|Wm\.?,?|Hy\.?,?|Thos\.?,?|Jas\.?,?|Saml\.?,?|Edwd\.?,?|Ed\.?,?|Richd\.?,?|Jno\.?,?|Dd\.?,?|John,?|Junr?\.?,?)\s*([A-Za-z].+)$",
    re.I,
)
_COMMON_FORENAMES = {
    "william", "george", "thomas", "henry", "john", "james", "charles", "edward",
    "arthur", "albert", "frederick", "robert", "david", "richard", "samuel",
    "joseph", "walter", "frank", "ernest", "alfred", "harry", "herbert",
    "harold", "sidney", "stanley", "percy", "reginald", "leonard", "francis",
    "benjamin", "daniel", "stephen", "philip", "edwin", "horace", "edgar",
    "ann", "mary", "sarah", "elizabeth", "jane", "margaret", "emma", "alice",
    "florence", "ellen", "clara", "harriet", "louisa", "charlotte", "martha",
}
_STRICT_SWAP_FORENAMES = {
    "john", "william", "thomas", "george", "henry", "james", "charles",
    "edward", "arthur", "albert", "alfred", "frederick", "robert", "david",
    "richard", "samuel", "joseph", "walter", "frank", "ernest", "harry",
    "herbert", "harold", "sidney", "stanley", "percy", "reginald", "leonard",
    "francis", "benjamin", "daniel", "stephen", "philip", "edwin", "horace",
    "edgar", "anthony", "christopher", "jabez", "isaac", "jacob", "abraham",
}
_ALL_FORENAME_TOKENS = _COMMON_FORENAMES | _STRICT_SWAP_FORENAMES | {
    "wm", "thos", "geo", "hy", "jas", "chas", "edwd", "ed", "rob", "dd",
    "richd", "saml", "jos", "benj", "chris", "fred", "cyril", "cecil",
    "raymond", "kenneth", "leslie", "norman", "ronald", "donald", "clifford",
    "wilfred", "hubert", "gilbert", "howard", "oliver", "victor", "arnold",
    "bernard", "gordon", "douglas", "maurice", "gerald", "geoffrey", "lawrence",
    "owen", "evan", "ivor", "idris", "trevor", "moses", "nathaniel", "solomon",
    "elijah", "enoch", "ezra", "amos", "ebenezer", "abel", "annie", "emily",
    "edith", "ethel", "ada", "rose", "beatrice", "bertha", "blanche",
    "catherine", "kate", "frances", "gertrude", "grace", "helen", "jessie",
    "lilian", "mabel", "maud", "nellie", "nora", "olive", "ruth", "susan",
    "winifred", "mrs", "miss",
}
_KNOWN_SINGLE_TRADES = {
    "labourer", "baker", "carpenter", "grocer", "butcher", "tailor", "painter",
    "plumber", "mason", "clerk", "gardener", "dressmaker", "agent", "manager",
    "widow", "ironworker", "steelworker", "trimmer", "dockman", "boilermaker",
    "fitter", "smith", "joiner", "plasterer", "draper", "shoemaker", "bootmaker",
    "watchmaker", "printer", "miner", "collier", "docker", "carter", "driver",
    "fireman", "guard", "porter", "signalman", "platelayer", "shunter", "seaman",
    "mariner", "fisherman", "brewer", "cooper", "saddler", "wheelwright",
    "upholsterer", "accountant", "solicitor", "surgeon", "physician", "chemist",
    "druggist", "stationer", "newsagent", "tobacconist", "confectioner",
    "fruiterer", "greengrocer", "fishmonger", "ironmonger", "jeweller",
    "optician", "photographer", "teacher", "schoolmaster", "minister",
    "clergyman", "curate", "vicar", "priest", "housekeeper", "laundress",
    "charwoman", "servant", "cook", "waiter", "barman", "publican", "innkeeper",
    "victualler", "broker", "merchant", "dealer", "contractor", "builder",
    "surveyor", "architect", "engineer", "secretary", "cashier", "collector",
    "inspector", "foreman", "constable", "policeman", "shipwright", "boatman",
    "pilot", "waterman", "rigger", "stoker", "moulder", "puddler", "roller",
    "furnaceman", "craneman", "tipper", "haulier", "ostler", "coachman",
    "groom", "nurse", "midwife", "musician", "artist", "traveller", "hawker",
    "watchman", "caretaker", "messenger", "postmaster", "postman", "lineman",
    "linesman", "checker", "weigher", "packer", "warehouseman", "shopkeeper",
    "assistant", "apprentice", "spinster", "gentleman", "yeoman", "farmer",
    "dairyman", "florist", "nurseryman", "seedsman", "chandler", "dyer",
    "currier", "tanner", "glazier", "slater", "tiler", "bricklayer",
    "brickmaker", "quarryman", "sawyer", "turner", "carver", "engraver",
    "bookbinder", "compositor", "cutler", "tinsmith", "coppersmith",
    "blacksmith", "whitesmith", "locksmith", "farrier", "brazier", "founder",
    "riveter", "caulker", "bundler", "annealer", "wiredrawer", "gasworker",
    "fuelworker", "cabinetmaker", "chairmaker", "basketmaker", "brushmaker",
    "hatter", "hosier", "milliner", "costumier", "outfitter", "clothier",
    "pawnbroker", "auctioneer", "valuer", "bailiff", "sexton", "registrar",
}
_STANDALONE_LIMITED_RE = re.compile(
    r"^(?:(?:&\s*)?Co\.?,?\s*)?(?:Ltd\.?|Limited\.?|Ld\.?)$",
    re.I,
)
_LEADING_LIMITED_RE = re.compile(
    r"^(?:(?:&\s*)?Co\.?,?\s*)?(?:Ltd\.?|Limited|Ld\.?)[,\s]+(.+)$",
    re.I,
)
_TRAILING_LIMITED_RE = re.compile(
    r"^(.+?),\s*(?:Ltd\.?|Limited|Ld\.?)\.?$",
    re.I,
)
_STANDALONE_AND_CO_RE = re.compile(
    r"^(?:&|and)\s+Co\.?,?$",
    re.I,
)
_LEADING_AND_CO_RE = re.compile(
    r"^(?:&|and)\s+Co\.?,?\s+(.+)$",
    re.I,
)


def _expand_forename_token(tok: str) -> str:
    key = tok.strip().rstrip(".,").lower()
    if key in FORENAME_ABBREV_MAP:
        return FORENAME_ABBREV_MAP[key]
    return tok.strip().rstrip(",")


def _append_to_forename(r: dict, token: str) -> None:
    tok = token.strip()
    if not tok:
        return
    fore = (r.get("forename") or "").strip()
    sur = (r.get("surname") or "").strip()
    if not fore:
        if tok.lower() not in sur.lower():
            r["forename"] = tok
    elif tok.lower() not in fore.lower():
        r["forename"] = f"{fore} {tok}".strip()


def clean_ltd_and_forename_leaks(r: dict) -> bool:
    """Phase 1 & Phase 2: strip Ltd./Limited and leaked forenames/initials/titles from trade."""
    tr = (r.get("trade") or "").strip()
    if not tr:
        return False

    # Phase 1a: standalone Ltd. / Limited / Co. Ltd.
    if _STANDALONE_LIMITED_RE.match(tr):
        suffix = "Limited" if "limited" in tr.lower() else "Ltd."
        fore = (r.get("forename") or "").strip()
        sur = (r.get("surname") or "").strip()
        if fore and suffix.lower() not in fore.lower() and "ltd" not in fore.lower():
            r["forename"] = f"{fore}, {suffix}"
        elif not fore and sur and suffix.lower() not in sur.lower() and "ltd" not in sur.lower():
            r["surname"] = f"{sur}, {suffix}"
        r["trade"] = ""
        return True

    # Phase 1b: leading Ltd., / Limited, / Ld., before a real trade (e.g. "Ltd., printers")
    m_lead_ltd = _LEADING_LIMITED_RE.match(tr)
    if m_lead_ltd:
        rest = m_lead_ltd.group(1).strip().lstrip(",. ")
        if rest and not rest.startswith("&"):
            suffix = "Limited" if "limited" in tr.lower()[:12] else "Ltd."
            fore = (r.get("forename") or "").strip()
            sur = (r.get("surname") or "").strip()
            if fore and suffix.lower() not in fore.lower() and "ltd" not in fore.lower():
                r["forename"] = f"{fore}, {suffix}"
            elif not fore and sur and suffix.lower() not in sur.lower() and "ltd" not in sur.lower():
                r["surname"] = f"{sur}, {suffix}"
            r["trade"] = rest
            return True

    # Phase 1c: trailing ", Ltd." or ", Limited" on a pure trade (e.g. "shipbrokers and shipowners, Limited")
    m_trail_ltd = _TRAILING_LIMITED_RE.match(tr)
    if m_trail_ltd and not re.search(r"\b(?:company|co\.?|bank|assurance|society|association)\b", m_trail_ltd.group(1), re.I):
        r["trade"] = m_trail_ltd.group(1).strip()
        return True

    # Phase 1d: standalone "& Co." / "& Co," / "and Co." -> move to forename/surname, clear trade
    if _STANDALONE_AND_CO_RE.match(tr):
        fore = (r.get("forename") or "").strip()
        sur = (r.get("surname") or "").strip()
        if fore and "& co" not in fore.lower() and "and co" not in fore.lower():
            r["forename"] = f"{fore} & Co."
        elif not fore and sur and "& co" not in sur.lower() and "and co" not in sur.lower():
            r["surname"] = f"{sur} & Co."
        r["trade"] = ""
        return True

    # Phase 1e: leading "& Co. <Trade>" / "and Co. <Trade>" -> move "& Co." to forename/surname, keep <Trade>
    m_lead_co = _LEADING_AND_CO_RE.match(tr)
    if m_lead_co:
        rest = m_lead_co.group(1).strip().lstrip(",. ")
        if rest:
            fore = (r.get("forename") or "").strip()
            sur = (r.get("surname") or "").strip()
            if fore and "& co" not in fore.lower() and "and co" not in fore.lower():
                r["forename"] = f"{fore} & Co."
            elif not fore and sur and "& co" not in sur.lower() and "and co" not in sur.lower():
                r["surname"] = f"{sur} & Co."
            r["trade"] = rest
            return True

    # Phase 2a: standalone "The"
    if tr == "The":
        bldg = (r.get("building_name") or "").strip()
        if bldg and not bldg.lower().startswith("the "):
            r["building_name"] = f"The {bldg}"
        r["trade"] = ""
        return True

    # Phase 2b: standalone single initial (e.g. "A.", "M.", "R.", "V.", "G.", "B", "W.")
    if re.match(r"^[A-Z]\.?$", tr):
        initial = tr.rstrip(".") + "."
        _append_to_forename(r, initial)
        r["trade"] = ""
        return True

    # Phase 2c: standalone abbreviated forename / Mrs. / junr. (e.g. "Geo.", "CHas.", "Wm,", "Mrs.", "Mrs,")
    m_fa = _FORENAME_ABBREV_RE.match(tr.rstrip(","))
    if m_fa:
        _append_to_forename(r, _expand_forename_token(m_fa.group(1)))
        r["trade"] = ""
        return True
    if re.match(r"^(?:Mrs?\.?,?|Miss|junr?\.?)$", tr, re.I):
        tok = "Mrs." if tr.lower().rstrip(".,") == "mrs" else tr.rstrip(",")
        _append_to_forename(r, tok)
        r["trade"] = ""
        return True
    if re.match(r"^(?:Mrs?\.?|Miss)\s+(?:[A-Z]\.?\s*)+$", tr) or re.match(r"^(?:Mrs?\.?|Miss)\s+[A-Z][a-z]+(?:\s+[A-Z]\.?)?,?$", tr):
        cleaned_mrs = re.sub(r"^(Mrs?)(?:\s+|(?=\.))", r"\1. ", tr.rstrip(",")).replace(".. ", ". ").strip()
        _append_to_forename(r, cleaned_mrs)
        r["trade"] = ""
        return True
    m_mrs_trade = re.match(r"^(Mrs?\.?|Miss)\s+([a-z].+)$", tr)
    if m_mrs_trade:
        tok = "Mrs." if m_mrs_trade.group(1).lower().rstrip(".") == "mrs" else m_mrs_trade.group(1)
        _append_to_forename(r, tok)
        r["trade"] = m_mrs_trade.group(2).strip()
        return True

    # Phase 2d: leading forename/initial + trade (e.g. "Hy. Labourer", "Wm. Ironworker", "Chas. Trimmer", "Geo, dockman")
    if tr.lower() == "geo. foreman":
        return False
    m_lt = _LEADING_FORENAME_TRADE_RE.match(tr)
    if m_lt:
        lead_raw = m_lt.group(1).strip().rstrip(",")
        rest = m_lt.group(2).strip()
        # Require either whitespace after lead_raw or a period in lead_raw (for Chas.EngineerDriver)
        if not re.match(r"^(?:do\.?|ditto)$", rest, re.I) and (" " in tr or "." in lead_raw or "," in m_lt.group(1)):
            if rest.lower() in _COMMON_FORENAMES:
                _append_to_forename(r, _expand_forename_token(lead_raw))
                _append_to_forename(r, rest.capitalize())
                r["trade"] = ""
                return True
            if not re.match(r"^[A-Z][a-z]+$", rest) or rest.lower() in _KNOWN_SINGLE_TRADES:
                _append_to_forename(r, _expand_forename_token(lead_raw))
                r["trade"] = rest
                return True

    return False


_STANDALONE_FLOOR_ROOM_RE = re.compile(
    r"^(?:(?:1st|2nd|3rd|4th|5th|ground|top|basement)\s+floor|no\.?\s*\d+\s+committee\s+room|.+(?:—|-)\s*(?:1st|2nd|3rd|4th|ground)\s+floor)\.?$",
    re.I,
)
_TRAILING_FLOOR_RE = re.compile(
    r",?\s*\b(?:1st|2nd|3rd|4th|5th|ground)\s+floor\.?$",
    re.I,
)
_LEADING_FORENAME_DO_RE = re.compile(
    r"^(Geo\.?|CHas\.?|Chas\.?|Wm\.?,?|Hy\.?,?|Thos\.?,?|Jas\.?,?|Saml\.?,?|Edwd\.?,?|Ed\.?,?|Richd\.?,?|Jno\.?,?|Dd\.?,?|John)\s+(do\.?|ditto)$",
    re.I,
)


def clean_phase3_floors_brackets_tel(r: dict) -> bool:
    """Phase 3: move floors/rooms to building_name, strip bracketed OCR noise, and split '<Forename> do.'."""
    tr = (r.get("trade") or "").strip()
    if not tr:
        return False
    changed_here = False

    # Strip footnote brackets [*...] and truncated OCR column-bleed [Tav, [Fitter, [House, [View
    if "[" in tr or "]" in tr:
        cleaned = re.sub(r"\s*\[\*[^\]]*\]?", "", tr).strip()
        cleaned = re.sub(r"\s*\[[^\]]*$", "", cleaned).strip()
        cleaned = cleaned.strip(" ,;[]")
        if cleaned != tr:
            r["trade"] = cleaned
            tr = cleaned
            changed_here = True
        if not tr:
            return True

    # Standalone floor or committee room -> move into building_name
    if _STANDALONE_FLOOR_ROOM_RE.match(tr):
        bldg = (r.get("building_name") or "").strip()
        floor_clean = tr.rstrip(".")
        if not bldg:
            r["building_name"] = floor_clean
        elif floor_clean.lower() not in bldg.lower():
            r["building_name"] = f"{bldg}, {floor_clean}"
        r["trade"] = ""
        return True

    # Trailing ", 2nd Floor." on a real trade
    m_tf = _TRAILING_FLOOR_RE.search(tr)
    if m_tf:
        tr = tr[:m_tf.start()].strip().rstrip(",")
        r["trade"] = tr
        changed_here = True

    # "<Abbrev Forename> do." (e.g. "Hy. do.") -> append expanded forename and leave "do." for ditto resolver
    m_fdo = _LEADING_FORENAME_DO_RE.match(tr)
    if m_fdo:
        _append_to_forename(r, _expand_forename_token(m_fdo.group(1)))
        r["trade"] = "do."
        return True

    return changed_here


_POST_NOMINAL_MAP = {
    "ma": "M.A.",
    "m.a": "M.A.",
    "md": "M.D.",
    "m.d": "M.D.",
    "mb": "M.B.",
    "m.b": "M.B.",
    "ba": "B.A.",
    "b.a": "B.A.",
}


def clean_phase4_short_tokens_and_grid(r: dict) -> bool:
    """Phase 4: move post-nominal degrees, comma-initials, suffixes, Cox shifts, and clear 1914 grid refs / 2 Do."""
    tr = (r.get("trade") or "").strip()
    if not tr:
        return False
    tl = tr.lower()

    # Post-nominal degrees (MA, MD, MB, BA, MPS) -> forename
    if tl in _POST_NOMINAL_MAP:
        _append_to_forename(r, _POST_NOMINAL_MAP[tl])
        r["trade"] = ""
        return True
    if tl in {"mps", "m.p.s.", "m.p.s"}:
        _append_to_forename(r, "M.P.S.")
        r["trade"] = ""
        return True

    # Comma-initials (e.g. "T,", "J,", "AE,", "WH,") -> forename
    m_ci = re.match(r"^([A-Z]{1,2}),$", tr)
    if m_ci:
        letters = m_ci.group(1)
        tok = ".".join(letters) + "."
        _append_to_forename(r, tok)
        r["trade"] = ""
        return True

    # Suffixes ("sen", "Jr.") -> surname
    if tl in {"sen", "sen.", "jr.", "jr"}:
        suf = "Sen." if tl.startswith("sen") else "Jun."
        sur_cur = (r.get("surname") or "").strip().rstrip(",")
        if sur_cur and not re.search(r"\b(?:junr?\.?|jr\.?|senr?\.?|sr\.?)$", sur_cur, re.I):
            r["surname"] = f"{sur_cur}, {suf}"
        r["trade"] = ""
        return True

    # 1914 map grid references ("C 4", "D 5", etc.) on blank-occupant rows
    if re.match(r"^[A-Z]\s+\d+$", tr) and not (r.get("surname") or "").strip() and not (r.get("forename") or "").strip():
        r["trade"] = ""
        return True

    # "2 Do", "1 Do", "2 Ditto", "2, Do."
    if re.match(r"^\d+,?\s+(?:do\.?|ditto)$", tr, re.I):
        r["trade"] = ""
        return True

    # Standalone "(3)" or "Rd."
    if tr in {"(3)", "Rd."}:
        r["trade"] = ""
        return True

    # Pure numbers, stray ")", "Return.", "Do. do." / "Do do"
    if re.match(r"^(?:\d+(?:-\d+)?|\)|return\.?|do\.?\s+do\.?)$", tr, re.I):
        if "do" in tl:
            r["trade"] = "do."
        else:
            r["trade"] = ""
        return True

    # Standalone or trailing phone numbers ("Tel. 2000", "—Tel. 3551", "Proprietors. Telephone 2416")
    if re.match(r"^[—\-]?\s*(?:tel\.?|telephone)\s*\d+\.?$", tr, re.I):
        r["trade"] = ""
        return True
    m_ph = re.search(r"[.;—\s]+\b(?:tel\.?|telephone)\s*\d+\.?$", tr, re.I)
    if m_ph and m_ph.start() >= 4:
        r["trade"] = tr[:m_ph.start()].strip(" .,;—")
        return True

    # Standalone hours or "Surgeon, -Daily From 4 To 5" / "Surgeon, 10 To 12 7 To 8"
    if re.match(r"^\d+\s+to\s+\d+(?:\s*[;,]|\s*$)", tr, re.I):
        r["trade"] = ""
        return True
    m_hr = re.match(r"^(Surgeon)[,\s—\-]+(?:daily\s+from\s+\d|from\s+\d|\d+\s+to\s+\d).*$", tr, re.I)
    if m_hr:
        r["trade"] = "Surgeon"
        return True

    # Numbered terrace/villa/place/lodge/cottage/building addresses in trade (e.g. "1 Eastgate villas", "1 Vine place", "3 Villas Building")
    if re.match(r"^\d+[A-Za-z]?\s+[A-Z][A-Za-z'\.\-\s]+\b(?:villas?|terrace|place|lodge|cottages?|buildings?)\.?$", tr, re.I):
        if not (r.get("building_name") or "").strip():
            r["building_name"] = tr.rstrip(".")
        r["trade"] = ""
        return True
    if re.match(r"^Nos?\.\s*\d+(?:-\d+)?\s+[A-Z].*(?:road|street|rd\.?|st\.?)\.?$", tr, re.I):
        r["trade"] = ""
        return True

    # Leading "1st Floor. <Trade>" / "2nd Floor. <Trade>"
    m_lf = re.match(r"^((?:1st|2nd|3rd|4th|ground)\s+floor)\.\s+(.+)$", tr, re.I)
    if m_lf:
        bldg = (r.get("building_name") or "").strip()
        fl = m_lf.group(1).strip()
        r["building_name"] = f"{bldg}, {fl}" if bldg and fl.lower() not in bldg.lower() else (bldg or fl)
        r["trade"] = m_lf.group(2).strip()
        return True

    # "2 The Firs", "4 Skinner street"
    if tr == "2 The Firs":
        if not (r.get("building_name") or "").strip():
            r["building_name"] = "2 The Firs"
        r["trade"] = ""
        return True
    if re.match(r"^\d+\s+[A-Z][a-z]+\s+(?:street|road|st\.?|rd\.?)$", tr, re.I):
        r["trade"] = ""
        return True

    # Shifted "Cox" surname in trade
    sur = (r.get("surname") or "").strip()
    fore = (r.get("forename") or "").strip()
    bldg = (r.get("building_name") or "").strip()
    if tr == "Cox" and sur.lower() != "cox":
        if sur.lower() == "stone merchant":
            r["surname"] = "Cox"
            r["trade"] = "Stone Merchant"
            return True
        if fore.lower() in {"ash cottage", "ivy cottage"}:
            r["forename"] = sur
            r["surname"] = "Cox"
            r["trade"] = ""
            return True
        if bldg == "" and fore and sur:
            r["building_name"] = f"{fore} {bldg}".strip() if bldg else fore
            r["forename"] = sur
            r["surname"] = "Cox"
            r["trade"] = ""
            return True
        if bldg == "Inn" and fore == "New" and sur == "John":
            r["building_name"] = "New Inn"
            r["forename"] = "John"
            r["surname"] = "Cox"
            r["trade"] = ""
            return True

    return False


_STANDALONE_PAREN_NUM_RE = re.compile(
    r"^\(\s*(?:\d[\d\s\-–,]*(?:\s+to\s+\d+)?|2nd\s+floor|1st\s+floor|3rd\s+floor|4th\s+floor)\s*\)\.?$",
    re.I,
)
_TRAILING_PAREN_NUM_RE = re.compile(
    r"^(.+?),?\s*\(\s*\d[\d\s\-–,]*(?:\s+to\s+\d+)?\s*\)\.?$",
    re.I,
)


def clean_parenthesized_numbers(r: dict) -> bool:
    """Strip trailing parenthesized room/suite/hour numbers from trades (e.g. 'solicitor (7-8)' -> 'solicitor')."""
    tr = (r.get("trade") or "").strip()
    if not tr:
        return False

    if _STANDALONE_PAREN_NUM_RE.match(tr):
        inner = tr.strip("(). ")
        if "floor" in inner.lower():
            bldg = (r.get("building_name") or "").strip()
            floor_norm = re.sub(r"\bfloor\b", "Floor", inner, flags=re.I)
            floor_norm = re.sub(r"\b(\d+)(?:st|nd|rd|th)\b", lambda m: m.group(1) + {"1": "st", "2": "nd", "3": "rd"}.get(m.group(1)[-1], "th"), floor_norm, flags=re.I)
            r["building_name"] = f"{bldg}, {floor_norm}" if bldg and floor_norm.lower() not in bldg.lower() else (bldg or floor_norm)
        r["trade"] = ""
        return True

    m_tp = _TRAILING_PAREN_NUM_RE.match(tr)
    if m_tp:
        left = m_tp.group(1).strip().rstrip(",")
        if left and not re.search(r"\b(?:hoists?|huts?|exchange)\b", left, re.I):
            r["trade"] = left
            return True

    return False


_VERIFIED_LOWER_CACHE: set[str] | None = None


def _get_verified_lower() -> set[str]:
    global _VERIFIED_LOWER_CACHE
    if _VERIFIED_LOWER_CACHE is None:
        import json
        vt_path = Path(__file__).resolve().parent.parent / "data" / "verified_trades.json"
        if vt_path.exists():
            raw = json.loads(vt_path.read_text(encoding="utf-8"))
            _VERIFIED_LOWER_CACHE = {
                v.strip().lower()
                for v in raw
                if len(v.strip()) >= 4 and v.strip().lower() not in {"g.w.r.", "building", "house", "office", "street", "road"}
            }
        else:
            _VERIFIED_LOWER_CACHE = set()
    return _VERIFIED_LOWER_CACHE


def clean_verified_prefix_and_semicolons(r: dict) -> bool:
    """Strip trailing branch/number/manager noise after a verified trade, and normalize ';' between real trades."""
    tr = (r.get("trade") or "").strip()
    if not tr:
        return False
    verified_lower = _get_verified_lower()

    # 1. Verified trade + delimiter + trailing noise
    m = re.match(r"^([^,;—\-:]+?)(?:\s*[,;—\-:]\s*)(.+)$", tr)
    if m:
        head = m.group(1).strip()
        tail = m.group(2).strip()
        if head.lower() in verified_lower:
            # 1a. Trailing numbers / grid refs / suite ranges / "13 Do." / "&C, 55"
            if re.match(r"^(?:&c,?\s*)?(?:\d[\d\s\-–,]*|\(\d[\d\s\-–,and]*\)|[A-Z]\s+\d+|\d+\s+do\.?)$", tail, re.I):
                r["trade"] = head
                return True
            # 1b. Trailing branch/etc./call-room/manager notes
            if (
                re.match(r"^(?:etc\.?\s*[;,]?\s*(?:and\s+at\b|and$)|and\s+at\b|telephone\s+call\s+room)", tail, re.I)
                or re.search(r"(?:—|\b[A-Z]\.\s*[A-Z]\.?\s+[A-Z][a-z]+\s+(?:manager|secretary)|secretary\s*&\s*manager)$", tail, re.I)
            ):
                r["trade"] = head
                return True
            # 1c. Trailing ", &c., and" (e.g. "grocers, tea dealers, &c., and")
            if re.search(r",\s*&c\.?,?\s*and$", tail, re.I):
                cleaned_tail = re.sub(r",?\s*&c\.?,?\s*and$", "", tail, flags=re.I).strip()
                r["trade"] = f"{head} and {cleaned_tail}" if cleaned_tail else head
                return True
            # 1d. Trailing house/building name ("1 The Firs", "American House", "Oakfield")
            if tail in {"1 The Firs", "American House", "Oakfield"}:
                if not (r.get("building_name") or "").strip():
                    r["building_name"] = tail
                r["trade"] = head
                return True

    # 2. Semicolon-separated real multi-trades (no digits or non-trade notes)
    if ";" in tr and not re.search(
        r"\b(?:chairman|clerk|surveyor|manager|secretary|cardiff|london|bristol|street|road|st\.?|rd\.?|tel\.?|floor|office|building|agent\s+for)\b|\d",
        tr,
        re.I,
    ):
        r["trade"] = re.sub(r"\s*;\s*", ", ", tr).strip(" ,")
        return True

    # 3. Full-string branch/address/Est. year/leading-&c cleanup
    orig_tr = tr
    # 3a. Leading "&C., " / "Etc., " / "Etc, "
    tr = re.sub(r"^(?:&c\.?|etc\.?)[,\s]+", "", tr, flags=re.I).strip()
    # 3b. Trailing "; and at ...", ", and , and at ...", ", and at <num/place>"
    tr = re.sub(r"\s*(?:[;,]|\&c\.?[;,]?)\s*(?:and\s*,?\s*)*and\s+at\b.*$", "", tr, flags=re.I).strip(" ,;")
    # 3c. Trailing ". Est. 1889"
    tr = re.sub(r"\.\s*est\.?\s*\d{4}\.?$", "", tr, flags=re.I).strip()
    # 3d. Trailing ", <num> <Street/Road>" (branch address)
    tr = re.sub(r",\s*\d+\s+[A-Z][a-z]+(?:[-\s](?:street|road|st\.?|rd\.?))\b.*$", "", tr, flags=re.I).strip(" ,;")
    # 3e. Full shifted row inside trade: "125 Baker Edward, grocer" / "126-7 White Charles, grocer"
    m_full_row = re.match(r"^(\d+(?:-\d+)?[A-Za-z]?)\s+([A-Z][A-Za-z'\-]+)\s+([A-Z][A-Za-z'\.\-]+),\s*(.+)$", tr)
    if m_full_row and not (r.get("surname") or "").strip():
        r["house_number"] = m_full_row.group(1).strip()
        r["surname"] = m_full_row.group(2).strip()
        r["forename"] = m_full_row.group(3).strip()
        r["trade"] = m_full_row.group(4).strip()
        return True
    if tr.lower() in {"etc.", "etc", "&c.", "&c"}:
        tr = ""
    if tr != orig_tr:
        r["trade"] = tr
        return True

    return False


def process_csv(
    path: Path,
    known_surnames: set[str] | None = None,
    street_name_pairs: dict[str, set[tuple[str, str]]] | None = None,
    known_buildings: set[str] | None = None,
) -> int:
    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        fieldnames = list(reader.fieldnames or [])
        rows = list(reader)

    changed = 0
    dropped = 0
    kept_rows = []
    grid_ref_re = re.compile(r"^[A-H]\s+\d+(?:\s*&\s*\d+)?$")
    for r in rows:
        row_changed = False
        sur = (r.get("surname") or "").strip()
        fore = (r.get("forename") or "").strip()
        tr = (r.get("trade") or "").strip()
        bldg_raw = (r.get("building_name") or "").strip()
        hn_raw = (r.get("house_number") or "").strip()

        # Drop spurious empty map-grid-reference rows (e.g. "B 4", "D 3")
        if hn_raw and grid_ref_re.match(hn_raw) and not bldg_raw and not sur and not fore and not tr:
            dropped += 1
            continue

        # Drop completely empty rows, 1897 NewportPast nav junk, and "From X to Y" street-header rows
        if not any((hn_raw, bldg_raw, sur, fore, tr)):
            dropped += 1
            continue
        if "back to previous page" in (sur + " " + fore + " " + tr).lower() or "back to search" in (sur + " " + fore + " " + tr).lower():
            dropped += 1
            continue
        if not fore and not tr and re.match(
            r"^\(?(?:from\s+\d+|\d+\s+[A-Z]).*?\bto\s+[A-Z].*?(?:street|st\.?|road|rd\.?|hill|parade|place|lane|terrace|wharf)[.)]*$",
            (f"{hn_raw} {sur}".strip()),
            re.I,
        ):
            dropped += 1
            continue
        if hn_raw == "58" and sur.lower().startswith("stow hill to north"):
            dropped += 1
            continue

        # Fix "senr." / "junr." in surname with "<RealSurname>, <Trade>" (or "<RealSurname>") in trade
        if sur.lower().rstrip(".") in {"senr", "junr", "jr", "sr"} and tr:
            m = re.match(r"^([A-Z][a-z'\-]+)(?:,\s*(.*))?$", tr)
            if m:
                r["surname"] = m.group(1)
                r["forename"] = f"{fore} {sur}".strip()
                r["trade"] = (m.group(2) or "").strip()
                row_changed = True
        elif tr.lower().startswith("senr. ") or tr.lower().startswith("junr. "):
            parts = tr.split(" ", 1)
            r["forename"] = f"{fore} {parts[0]}".strip()
            r["trade"] = parts[1].strip()
            row_changed = True

        # Split packed "Surname Forename" / "Surname Mrs. Forename" when forename is empty
        if not fore and sur and not PACKED_FIRM_RE.search(sur):
            m_pn = PACKED_NAME_RE.match(sur)
            if m_pn:
                r["surname"] = m_pn.group(1).strip()
                r["forename"] = m_pn.group(2).strip()
                sur = r["surname"]
                fore = r["forename"]
                row_changed = True

        # Fix numeric house number stranded in building_name when house_number is empty
        bldg = (r.get("building_name") or "").strip()
        hn = (r.get("house_number") or "").strip()
        if not hn and bldg and re.match(r"^\d+[A-Za-z]?(?:-\d+[A-Za-z]?)?$", bldg):
            r["house_number"] = bldg
            r["building_name"] = ""
            hn = bldg
            bldg = ""
            row_changed = True

        # Fix forename stranded in building_name when house_number is empty
        if not hn and bldg and FORE_BLDG_RE.match(bldg) and not BLDG_SUFFIX_RE.search(bldg):
            if not sur and fore and fore[0].isupper():
                r["surname"] = fore
                r["forename"] = bldg
                r["building_name"] = ""
                sur = r["surname"]
                fore = r["forename"]
                row_changed = True
            elif not fore and sur and sur[0].isupper():
                r["forename"] = bldg
                r["building_name"] = ""
                fore = r["forename"]
                row_changed = True

        # Fix 1933 rows where house name is in surname and "RealSurname, RealForename" is in forename
        if (r.get("year") or "").strip() == "1933" and sur and fore:
            m_33 = re.match(r"^([A-Z][A-Za-z'\-]+),\s+([A-Z].*)$", fore)
            if m_33:
                r["building_name"] = f"{bldg}, {sur}" if bldg else sur
                r["surname"] = m_33.group(1).strip()
                r["forename"] = m_33.group(2).strip()
                bldg = r["building_name"]
                sur = r["surname"]
                fore = r["forename"]
                row_changed = True

        # Fix forename-only in surname/forename with real surname stranded in trade (e.g. Bedford Rd 1898 No. 15: William | Wilson)
        if ((not sur and fore.lower() in COMMON_FORE) or (not fore and sur.lower() in COMMON_FORE)) and tr:
            if (
                re.match(r"^[A-Z][a-z'\-]+$", tr)
                and tr.lower() not in NON_SURNAME_WORDS
                and not re.search(r"(?:ers|ors|ists|wrights|smiths|makers|keepers|dealers)$", tr, re.I)
            ):
                r["forename"] = fore or sur
                r["surname"] = tr
                r["trade"] = ""
                sur = r["surname"]
                fore = r["forename"]
                tr = ""
                row_changed = True

        # Normalize "Surname Initials & Son/Co/Bros" -> forename="Initials", surname="Surname & Son/Co/Bros"
        # and "Initials & Son Surname" -> forename="Initials", surname="Surname & Son"
        full_firm = f"{sur} {fore}".strip()
        m_firm = re.match(
            r"^([A-Z][a-z'\-]+)\s+((?:[A-Z]\.?\s*){1,3})\s*(&\s*(?:Sons?|Co\.?|Bros\.?)(?:\s+Ltd\.?)?)$",
            full_firm,
        )
        if m_firm:
            new_fore = m_firm.group(2).strip()
            new_sur = f"{m_firm.group(1)} {m_firm.group(3).strip()}"
            if r["forename"] != new_fore or r["surname"] != new_sur:
                r["forename"] = new_fore
                r["surname"] = new_sur
                fore, sur = new_fore, new_sur
                row_changed = True
        elif sur and not fore:
            m_front = re.match(
                r"^((?:[A-Z]\.?\s*){1,3})\s*(&\s*(?:Sons?|Co\.?|Bros\.?))\s+([A-Z][a-z'\-]+)$",
                sur,
            )
            if m_front:
                r["forename"] = m_front.group(1).strip()
                r["surname"] = f"{m_front.group(3)} {m_front.group(2).strip()}"
                fore, sur = r["forename"], r["surname"]
                row_changed = True

        # Fix Esq. (and trailing M.D./J.P./C.E.) stranded in forename so it renders after surname
        if sur == "Knowles, William" and fore.startswith("Esq., 3 Clarence"):
            r["surname"] = "Knowles, Esq."
            r["forename"] = "William"
            sur, fore = r["surname"], r["forename"]
            row_changed = True
        elif sur and fore:
            m_esq = re.match(r"^(.+?)[,\s]+(Esq\.?(?:,\s*(?:M\.D\.|J\.P\.|C\.E\.))?)$", fore, re.I)
            if m_esq and ", Esq" not in sur:
                suffix = re.sub(r"\bEsq\b\.?", "Esq.", m_esq.group(2).strip(), flags=re.I)
                r["forename"] = m_esq.group(1).strip()
                r["surname"] = f"{sur}, {suffix}"
                sur, fore = r["surname"], r["forename"]
                row_changed = True

        # Move leading medical qualification in trade (e.g. "M.D., surgery", "M.D. surgery", "F.R.C.S., surgery") onto surname
        if sur and fore and tr:
            m_med = re.match(r"^(M\.D\.|F\.R\.C\.S\.I?\.|L\.R\.C\.P\.|M\.B\.)[,\s]+(.+)$", tr, re.I)
            if m_med and m_med.group(1).upper() not in sur.upper():
                r["surname"] = f"{sur}, {m_med.group(1).upper()}"
                r["trade"] = m_med.group(2).strip().capitalize() if m_med.group(2).strip().lower() == "surgery" else m_med.group(2).strip()
                sur = r["surname"]
                tr = r["trade"]
                row_changed = True

        # Swap unambiguous Tier-1 & cross-year-verified Tier-2 surname/forename reversals
        if known_surnames and sur and fore and "," not in sur and "," not in fore and not PACKED_FIRM_RE.search(sur + " " + fore):
            sur_first = sur.split()[0].lower().rstrip(".")
            fore_low = fore.lower()
            st_cur = (r.get("street") or "").strip()
            swapped_ok = bool(street_name_pairs and (fore_low, sur_first) in street_name_pairs.get(st_cur, set()))
            if (
                re.match(r"^[A-Z][a-z'\-]+$", fore)
                and fore_low in known_surnames
                and fore_low not in ALL_FORE_SET
                and (
                    TITLE_REV_RE.match(sur)
                    or INITIALS_REV_RE.match(sur)
                    or (sur_first in UNAMBIGUOUS_FORE_SET and (sur_first not in known_surnames or swapped_ok))
                    or (sur_first in ALL_FORE_SET and swapped_ok and not (street_name_pairs and (sur_first, fore_low) in street_name_pairs.get(st_cur, set())))
                )
            ):
                r["surname"], r["forename"] = fore, sur
                sur, fore = r["surname"], r["forename"]
                row_changed = True

        # Fix 1915 Caine Street -> Caerleon Road, 1903 Chesterfield Street -> Chepstow Road,
        # 1927 Barrack Road -> Barrack Hill, 1914 Victoria Road stray grid ref, and 4+ digit non-house numbers
        yr_cur = (r.get("year") or "").strip()
        if yr_cur == "1915" and r.get("street") == "Caine Street":
            r["street"] = "Caerleon Road"
            row_changed = True
        elif yr_cur == "1903" and r.get("street") == "Chesterfield Street":
            r["street"] = "Chepstow Road"
            row_changed = True
        elif yr_cur == "1927" and r.get("street") == "Barrack Road":
            r["street"] = "Barrack Hill"
            row_changed = True
        elif yr_cur == "1914" and r.get("street") == "Victoria Road" and tr == "D 5":
            r["trade"] = ""
            tr = ""
            row_changed = True
        elif yr_cur == "1936" and r.get("street") == "Stow Hill":
            if sur == "Rennie" and not fore and tr.lower() == "taylor and till":
                r["surname"] = "Rennie, Taylor & Till"
                r["trade"] = "Auctioneers, Valuers & Estate Agents"
                sur, tr = r["surname"], r["trade"]
                row_changed = True
            elif hn == "8" and sur == "Miss M. I." and not fore and tr == "Wall Papers Stores":
                r["building_name"] = "Wall Papers Stores Ltd."
                r["surname"] = "Hallett"
                r["forename"] = "Miss M. I."
                r["trade"] = "Manageress"
                sur, fore, tr = r["surname"], r["forename"], r["trade"]
                row_changed = True
        elif yr_cur == "1936" and r.get("street") == "Commercial Road" and hn == "47" and sur == "Jones" and fore == "Godfrey [Co.":
            r["forename"] = "Godfrey"
            fore = "Godfrey"
            row_changed = True
        elif r.get("street") == "Havelock Street":
            if yr_cur == "1876":
                if sur == "English" and "Calvinistic" in tr:
                    r["building_name"] = "English Calvinistic Methodist Presbyterian Church"
                    r["surname"] = ""
                    r["trade"] = ""
                    sur, tr = "", ""
                    row_changed = True
                elif sur == "Turner J. T. school":
                    r["surname"] = "Turner"
                    r["forename"] = "J. T."
                    r["trade"] = "School"
                    sur, fore, tr = "Turner", "J. T.", "School"
                    row_changed = True
            elif yr_cur == "1894" and sur in {"James", "John"} and fore in {"Daniells", "Williams", "Jones", "Whelan"}:
                r["surname"], r["forename"] = fore, sur
                sur, fore = r["surname"], r["forename"]
                row_changed = True
            elif yr_cur == "1905":
                if hn == "4" and sur == "Wheelan" and fore == "Jas. shopkeeper":
                    r["forename"] = "Jas."
                    r["trade"] = "Shopkeeper"
                    fore, tr = "Jas.", "Shopkeeper"
                    row_changed = True
                elif sur == "Presbyterian" and fore == "Chapel":
                    r["building_name"] = "Presbyterian Chapel"
                    r["surname"] = ""
                    r["forename"] = ""
                    sur, fore = "", ""
                    row_changed = True
            elif yr_cur == "1913" and sur == "John" and fore == "surgery" and "McGinn" in tr:
                r["surname"] = "McGinn, M.D."
                r["forename"] = "John"
                r["trade"] = "Surgery"
                sur, fore, tr = r["surname"], r["forename"], r["trade"]
                row_changed = True
            elif yr_cur == "1914" and sur == "John" and tr == "McGinn":
                r["surname"] = "McGinn"
                r["forename"] = "John"
                r["trade"] = ""
                sur, fore, tr = "McGinn", "John", ""
                row_changed = True
            elif yr_cur == "1915" and sur == "John" and fore == "McGinn" and "surgery" in tr.lower():
                r["surname"] = "McGinn, M.D."
                r["forename"] = "John"
                r["trade"] = "Surgery"
                sur, fore, tr = r["surname"], r["forename"], r["trade"]
                row_changed = True
            elif yr_cur == "1924" and "F.R.C.S." in sur and fore == "McGinn John":
                r["surname"] = "McGinn, F.R.C.S."
                r["forename"] = "John"
                r["trade"] = "Surgery"
                sur, fore, tr = r["surname"], r["forename"], r["trade"]
                row_changed = True
            elif yr_cur == "1925" and sur == "McGinn" and fore == "John" and "F.R.C.S." in tr:
                r["surname"] = "McGinn, F.R.C.S."
                r["trade"] = "Surgery"
                sur, tr = r["surname"], r["trade"]
                row_changed = True
        elif yr_cur == "1893" and r.get("street") == "Duke Street" and hn == "1878":
            r["house_number"] = ""
            row_changed = True
        elif yr_cur == "1933" and r.get("street") == "High Street" and hn == "41609":
            r["house_number"] = ""
            if sur == "WE & Co Ltd Evans":
                r["surname"] = "Evans WE & Co Ltd"
                sur = r["surname"]
            row_changed = True
        elif yr_cur == "1950" and r.get("street") == "Melfort Road" and hn == "1032":
            r["house_number"] = ""
            row_changed = True
        elif known_surnames and ((sur and not fore) or (fore and not sur)) and tr:
            if tr.lower() in known_surnames and looks_like_fore(sur or fore):
                r["forename"] = fore or sur
                r["surname"] = tr
                r["trade"] = ""
                sur = r["surname"]
                fore = r["forename"]
                tr = ""
                row_changed = True
        elif known_surnames and known_buildings and not bldg and sur and fore and tr:
            if sur.lower() in known_buildings and looks_like_fore(fore) and tr.lower() in known_surnames:
                r["building_name"] = sur
                r["surname"] = tr
                r["trade"] = ""
                bldg = r["building_name"]
                sur = r["surname"]
                tr = ""
                row_changed = True

        # Normalize "Surname Initials & Son/Co/Bros" -> forename="Initials", surname="Surname & Son/Co/Bros"
        # and "Initials & Son Surname" -> forename="Initials", surname="Surname & Son"
        full_firm = f"{sur} {fore}".strip()
        m_firm = re.match(
            r"^([A-Z][a-z'\-]+)\s+((?:[A-Z]\.?\s*){1,3})\s*(&\s*(?:Sons?|Co\.?|Bros\.?)(?:\s+Ltd\.?)?)$",
            full_firm,
        )
        if m_firm:
            new_fore = m_firm.group(2).strip()
            new_sur = f"{m_firm.group(1)} {m_firm.group(3).strip()}"
            if r["forename"] != new_fore or r["surname"] != new_sur:
                r["forename"] = new_fore
                r["surname"] = new_sur
                fore, sur = new_fore, new_sur
                row_changed = True
        elif sur and not fore:
            m_front = re.match(
                r"^((?:[A-Z]\.?\s*){1,3})\s*(&\s*(?:Sons?|Co\.?|Bros\.?))\s+([A-Z][a-z'\-]+)$",
                sur,
            )
            if m_front:
                r["forename"] = m_front.group(1).strip()
                r["surname"] = f"{m_front.group(3)} {m_front.group(2).strip()}"
                fore, sur = r["forename"], r["surname"]
                row_changed = True

        # Fix Esq. (and trailing M.D./J.P./C.E.) stranded in forename so it renders after surname
        if sur == "Knowles, William" and fore.startswith("Esq., 3 Clarence"):
            r["surname"] = "Knowles, Esq."
            r["forename"] = "William"
            sur, fore = r["surname"], r["forename"]
            row_changed = True
        elif sur and fore:
            m_esq = re.match(r"^(.+?)[,\s]+(Esq\.?(?:,\s*(?:M\.D\.|J\.P\.|C\.E\.))?)$", fore, re.I)
            if m_esq and ", Esq" not in sur:
                suffix = re.sub(r"\bEsq\b\.?", "Esq.", m_esq.group(2).strip(), flags=re.I)
                r["forename"] = m_esq.group(1).strip()
                r["surname"] = f"{sur}, {suffix}"
                sur, fore = r["surname"], r["forename"]
                row_changed = True

        # Move leading medical qualification in trade (e.g. "M.D., surgery", "M.D. surgery", "F.R.C.S., surgery") onto surname
        if sur and fore and tr:
            m_med = re.match(r"^(M\.D\.|F\.R\.C\.S\.I?\.|L\.R\.C\.P\.|M\.B\.)[,\s]+(.+)$", tr, re.I)
            if m_med and m_med.group(1).upper() not in sur.upper():
                r["surname"] = f"{sur}, {m_med.group(1).upper()}"
                r["trade"] = m_med.group(2).strip().capitalize() if m_med.group(2).strip().lower() == "surgery" else m_med.group(2).strip()
                sur = r["surname"]
                tr = r["trade"]
                row_changed = True

        # Swap unambiguous Tier-1 & cross-year-verified Tier-2 surname/forename reversals
        if known_surnames and sur and fore and "," not in sur and "," not in fore and not PACKED_FIRM_RE.search(sur + " " + fore):
            sur_first = sur.split()[0].lower().rstrip(".")
            fore_low = fore.lower()
            st_cur = (r.get("street") or "").strip()
            swapped_ok = bool(street_name_pairs and (fore_low, sur_first) in street_name_pairs.get(st_cur, set()))
            if (
                re.match(r"^[A-Z][a-z'\-]+$", fore)
                and fore_low in known_surnames
                and fore_low not in ALL_FORE_SET
                and (
                    TITLE_REV_RE.match(sur)
                    or INITIALS_REV_RE.match(sur)
                    or (sur_first in UNAMBIGUOUS_FORE_SET and (sur_first not in known_surnames or swapped_ok))
                    or (sur_first in ALL_FORE_SET and swapped_ok and not (street_name_pairs and (sur_first, fore_low) in street_name_pairs.get(st_cur, set())))
                )
            ):
                r["surname"], r["forename"] = fore, sur
                sur, fore = r["surname"], r["forename"]
                row_changed = True

        # Fix 1915 Caine Street -> Caerleon Road, 1903 Chesterfield Street -> Chepstow Road,
        # 1927 Barrack Road -> Barrack Hill, 1914 Victoria Road stray grid ref, and 4+ digit non-house numbers
        yr_cur = (r.get("year") or "").strip()
        if yr_cur == "1915" and r.get("street") == "Caine Street":
            r["street"] = "Caerleon Road"
            row_changed = True
        elif yr_cur == "1903" and r.get("street") == "Chesterfield Street":
            r["street"] = "Chepstow Road"
            row_changed = True
        elif yr_cur == "1927" and r.get("street") == "Barrack Road":
            r["street"] = "Barrack Hill"
            row_changed = True
        elif yr_cur == "1914" and r.get("street") == "Victoria Road" and tr == "D 5":
            r["trade"] = ""
            tr = ""
            row_changed = True
        elif yr_cur == "1936" and r.get("street") == "Stow Hill":
            if sur == "Rennie" and not fore and tr.lower() == "taylor and till":
                r["surname"] = "Rennie, Taylor & Till"
                r["trade"] = "Auctioneers, Valuers & Estate Agents"
                sur, tr = r["surname"], r["trade"]
                row_changed = True
            elif hn == "8" and sur == "Miss M. I." and not fore and tr == "Wall Papers Stores":
                r["building_name"] = "Wall Papers Stores Ltd."
                r["surname"] = "Hallett"
                r["forename"] = "Miss M. I."
                r["trade"] = "Manageress"
                sur, fore, tr = r["surname"], r["forename"], r["trade"]
                row_changed = True
        elif yr_cur == "1936" and r.get("street") == "Commercial Road" and hn == "47" and sur == "Jones" and fore == "Godfrey [Co.":
            r["forename"] = "Godfrey"
            fore = "Godfrey"
            row_changed = True
        elif r.get("street") == "Havelock Street":
            if yr_cur == "1876":
                if sur == "English" and "Calvinistic" in tr:
                    r["building_name"] = "English Calvinistic Methodist Presbyterian Church"
                    r["surname"] = ""
                    r["trade"] = ""
                    sur, tr = "", ""
                    row_changed = True
                elif sur == "Turner J. T. school":
                    r["surname"] = "Turner"
                    r["forename"] = "J. T."
                    r["trade"] = "School"
                    sur, fore, tr = "Turner", "J. T.", "School"
                    row_changed = True
            elif yr_cur == "1894" and sur in {"James", "John"} and fore in {"Daniells", "Williams", "Jones", "Whelan"}:
                r["surname"], r["forename"] = fore, sur
                sur, fore = r["surname"], r["forename"]
                row_changed = True
            elif yr_cur == "1905":
                if hn == "4" and sur == "Wheelan" and fore == "Jas. shopkeeper":
                    r["forename"] = "Jas."
                    r["trade"] = "Shopkeeper"
                    fore, tr = "Jas.", "Shopkeeper"
                    row_changed = True
                elif sur == "Presbyterian" and fore == "Chapel":
                    r["building_name"] = "Presbyterian Chapel"
                    r["surname"] = ""
                    r["forename"] = ""
                    sur, fore = "", ""
                    row_changed = True
            elif yr_cur == "1913" and sur == "John" and fore == "surgery" and "McGinn" in tr:
                r["surname"] = "McGinn, M.D."
                r["forename"] = "John"
                r["trade"] = "Surgery"
                sur, fore, tr = r["surname"], r["forename"], r["trade"]
                row_changed = True
            elif yr_cur == "1914" and sur == "John" and tr == "McGinn":
                r["surname"] = "McGinn"
                r["forename"] = "John"
                r["trade"] = ""
                sur, fore, tr = "McGinn", "John", ""
                row_changed = True
            elif yr_cur == "1915" and sur == "John" and fore == "McGinn" and "surgery" in tr.lower():
                r["surname"] = "McGinn, M.D."
                r["forename"] = "John"
                r["trade"] = "Surgery"
                sur, fore, tr = r["surname"], r["forename"], r["trade"]
                row_changed = True
            elif yr_cur == "1924" and "F.R.C.S." in sur and fore == "McGinn John":
                r["surname"] = "McGinn, F.R.C.S."
                r["forename"] = "John"
                r["trade"] = "Surgery"
                sur, fore, tr = r["surname"], r["forename"], r["trade"]
                row_changed = True
            elif yr_cur == "1925" and sur == "McGinn" and fore == "John" and "F.R.C.S." in tr:
                r["surname"] = "McGinn, F.R.C.S."
                r["trade"] = "Surgery"
                sur, tr = r["surname"], r["trade"]
                row_changed = True
        elif yr_cur == "1893" and r.get("street") == "Duke Street" and hn == "1878":
            r["house_number"] = ""
            row_changed = True
        elif yr_cur == "1933" and r.get("street") == "High Street" and hn == "41609":
            r["house_number"] = ""
            if sur == "WE & Co Ltd Evans":
                r["surname"] = "Evans WE & Co Ltd"
                sur = r["surname"]
            row_changed = True
        elif yr_cur == "1950" and r.get("street") == "Melfort Road" and hn == "1032":
            r["house_number"] = ""
            row_changed = True

        # Fix Albert Terrace No. 3 (Engineers' Arms), No. 19 (1910), and No. 24 (Camelly Cottage / Camley House)
        if r.get("street") == "Albert Terrace":
            hn = (r.get("house_number") or "").strip()
            yr = (r.get("year") or "").strip()
            if hn == "19" and yr == "1910" and "B. & M.R." in fore:
                r["forename"] = fore.replace("B. & M.R.", "").strip()
                r["trade"] = "Brecon & Merthyr Railway"
                row_changed = True
            if hn == "3":
                if yr in {"1895", "1904", "1908", "1910", "1933"} and "engineer" in tr.lower():
                    r["building_name"] = "Engineers' Arms"
                    r["trade"] = ""
                    row_changed = True
                elif yr == "1894" and "engineer" in fore.lower():
                    r["surname"] = "Witts"
                    r["forename"] = "F."
                    row_changed = True
                elif yr == "1913" and "witts" in tr.lower():
                    r["building_name"] = "Engineers' Arms"
                    r["surname"] = "Witts"
                    r["forename"] = "E. S."
                    r["trade"] = ""
                    row_changed = True
                elif yr == "1927" and "witts" in tr.lower():
                    r["building_name"] = "Engineers' Arms"
                    r["surname"] = "Witts"
                    r["forename"] = "Hubert H."
                    r["trade"] = ""
                    row_changed = True
                elif yr == "1936" and sur == "Miss" and "Witts" in fore:
                    r["surname"] = "Witts"
                    r["forename"] = "Miss Laura L."
                    row_changed = True
                elif yr in {"1938", "1946"} and "engineer" in sur.lower():
                    r["building_name"] = "Engineers' Arms"
                    r["surname"] = "Witts"
                    r["forename"] = "Miss Laura L."
                    r["trade"] = ""
                    row_changed = True
                elif yr == "1950" and "engineers arms" in tr.lower():
                    r["building_name"] = "Engineers' Arms"
                    r["trade"] = ""
                    row_changed = True
            elif hn == "24":
                if yr == "1913" and sur == "Reginald" and tr == "Poole":
                    r["building_name"] = "Camelly Cottage"
                    r["surname"] = "Poole"
                    r["forename"] = "Reginald"
                    r["trade"] = ""
                    row_changed = True
                elif yr == "1920" and sur == "Camelly" and "Poole" in fore:
                    r["building_name"] = "Camelly Cottage"
                    r["surname"] = "Poole"
                    r["forename"] = "Reginald"
                    row_changed = True
                elif yr == "1933" and sur == "Camley House" and "Griffiths" in fore:
                    r["building_name"] = "Camley House"
                    r["surname"] = "Griffiths"
                    r["forename"] = "BTA"
                    row_changed = True

        # Fix Canal Street (1936) Nos. 1, 2, 3, 4h->4, 8, 9
        if r.get("street") == "Canal Street" and (r.get("year") or "").strip() == "1936":
            hn_cs = (r.get("house_number") or "").strip()
            if hn_cs == "1" and sur == "John" and fore == "Ernest" and tr == "Holder":
                r["surname"] = "Holder"
                r["forename"] = "John Ernest"
                r["trade"] = "Labourer"
                row_changed = True
            elif hn_cs == "2" and sur == "Lee" and not tr:
                r["trade"] = "Mason"
                row_changed = True
            elif hn_cs == "3" and sur == "Yhnell" and not tr:
                r["trade"] = "Steelworker"
                row_changed = True
            elif hn_cs == "4h" and sur == "Cale":
                r["house_number"] = "4"
                r["trade"] = "Steelworker"
                row_changed = True
            elif hn_cs == "8" and sur == "Morrish" and not tr:
                r["trade"] = "Caretaker"
                row_changed = True
            elif hn_cs == "9" and sur == "John" and tr == "MacCarthy":
                r["surname"] = "MacCarthy"
                r["forename"] = "John"
                r["trade"] = "Docker"
                row_changed = True

        # Fix 1886 Canal Parade Nos. 55-76 + Ship & Castle mislabeled as Canal Street
        if r.get("street") == "Canal Street" and (r.get("year") or "").strip() == "1886":
            hn_86 = (r.get("house_number") or "").strip()
            if (
                hn_86 in {"55", "56", "57", "59", "62", "63", "64", "68", "74-5", "76"}
                or bldg_raw == "Ship & Castle"
                or (
                    not hn_86
                    and (
                        "board of health hospital" in fore.lower()
                        or "batchelor's timber yard" in fore.lower()
                        or (sur == "Palmer" and fore == "James")
                        or (sur == "Hurton" and fore in {"Charles", "Chas."})
                    )
                )
            ):
                r["street"] = "Canal Parade"
                row_changed = True

        for col in ("building_name", "trade", "surname", "forename"):
            old_val = r.get(col) or ""
            new_val = fix_junction_hyphens(strip_edge_dashes(fix_ho(old_val, col)))
            if new_val != old_val:
                r[col] = new_val
                row_changed = True

        # Mini-Plan A: Expand Cot->Cottage, Vil/v->Villa, Vw->View, h->House & capitalize second word in house names
        def _norm_house(s: str) -> str:
            s = re.sub(r"\b([A-Za-z][A-Za-z'\-]{2,})\s+(?:cot\.?|c\.?)(?=\b|\s|$)", r"\1 Cottage", s, flags=re.I)
            s = re.sub(r"\b([A-Za-z][A-Za-z'\-]{2,})\s+(?:vil\.?|v\.?)(?=\b|\s|$)", r"\1 Villa", s, flags=re.I)
            s = re.sub(r"\b([A-Za-z][A-Za-z'\-]{2,})\s+vw\.?(?=\b|\s|$)", r"\1 View", s, flags=re.I)
            s = re.sub(r"\b([A-Za-z][A-Za-z'\-]{2,})\s+h\.?(?=\b|\s|$)", r"\1 House", s, flags=re.I)
            s = re.sub(r"\b([A-Za-z][A-Za-z'\-]{2,})\s+lo\.?(?=\b|\s|$)", r"\1 Lodge", s, flags=re.I)
            s = re.sub(
                r"\b([A-Za-z][A-Za-z'\-]{2,})\s+(house|cottage|villa|view|wharf)\b",
                lambda m: f"{m.group(1)} {m.group(2).capitalize()}",
                s,
                flags=re.I,
            )
            return s

        for col in ("building_name", "trade"):
            old_v = (r.get(col) or "").strip()
            if old_v and (col == "building_name" or not re.search(r"\b(?:boarding|lodging|eating|refreshment|public|coffee|club|custom|watch|mission|school|station|gas|bake|ware|work|ale|wine|beer|hotel|inn|tavern|office|store|shop)\b", old_v, re.I)):
                new_v = _norm_house(old_v)
                if new_v != old_v:
                    r[col] = new_v
                    row_changed = True

        # Fix building_name holding a known surname while surname holds a forename (e.g. 1894 Havelock St: bldg=Holmes | sur=John)
        if known_surnames and bldg and not fore and sur and bldg.lower() in known_surnames and looks_like_fore(sur):
            r["surname"] = bldg
            r["forename"] = sur
            r["building_name"] = ""
            bldg = ""
            sur = r["surname"]
            fore = r["forename"]
            row_changed = True

        # Fix "Surname | '' | Forename, Trade" (e.g. 1902 Havelock St: Daniels | '' | James, signalman)
        if sur and not fore and not PACKED_FIRM_RE.search(sur) and re.match(r"^[A-Z][a-z'\-]+$", sur) and tr and "," in tr:
            tr_left, tr_right = [x.strip() for x in tr.split(",", 1)]
            if tr_left and tr_right and looks_like_fore(tr_left) and not re.search(r"\b(?:house|cottage|villa|inn|hotel|street|road|etc)\b", tr_left, re.I):
                r["forename"] = tr_left
                r["trade"] = tr_right
                fore = r["forename"]
                tr = r["trade"]
                row_changed = True

        # Fix 1914-style forename-only stranded in trade when forename is empty (e.g. Daley | '' | Wm.)
        if (
            sur
            and not fore
            and not PACKED_FIRM_RE.search(sur)
            and re.match(r"^[A-Z][a-z'\-]+$", sur)
            and tr
            and re.match(
                r"^(?:Mrs?\.?|Miss|Rev\.?|Dr\.?|Wm\.?|Geo\.?|Chas\.?|Thos\.?|Hy\.?|Jas\.?|Edwd\.?|Richd\.?|Robt\.?|Jos\.?|Saml\.?|Benj\.?|Fredk\.?|John|William|George|Charles|Thomas|Henry|James|Edward|Richard|Robert|Joseph|Samuel|Benjamin|Frederick|Walter|Ernest|Frank|Harry|Edwin|Herbert|David|Daniel|Alfred|Arthur|Albert)(?:\s+[A-Z]\.?){0,2}$",
                tr,
            )
        ):
            r["forename"] = tr
            r["trade"] = ""
            fore = tr
            tr = ""
            row_changed = True

        # Move title+forename stranded in trade -> forename when forename is empty (e.g. Vaughan | "" | Miss Jessie)
        if (
            sur
            and not fore
            and not PACKED_FIRM_RE.search(sur)
            and re.match(r"^[A-Z][a-z'\-]+$", sur)
            and tr
            and "," not in tr
            and re.match(r"^(?:Mrs?\.?|Miss|Rev\.?|Dr\.?)\s+[A-Z][A-Za-z.\s]{0,18}$", tr)
            and not re.search(r"\b(?:manager|manageress|laundress|dressmaker|teacher|nurse|clerk|agent|widow)\b", tr, re.I)
        ):
            r["forename"] = tr
            r["trade"] = ""
            fore = tr
            tr = ""
            row_changed = True

        # Fix OCR "I Church View" / "l Church View" -> "1 Church View"
        for col in ("building_name", "trade"):
            v_icv = (r.get(col) or "").strip()
            if re.match(r"^[Il]\s+([A-Z][a-z]+\s+(?:View|Terrace|Place|Cottage|Villa))$", v_icv):
                r[col] = "1 " + v_icv[2:]
                row_changed = True

        # Move known building names out of trade -> building_name (and split "<Trade>, <KnownBuilding>")
        bldg_cur = (r.get("building_name") or "").strip()
        tr_cur = (r.get("trade") or "").strip()
        if not bldg_cur and tr_cur:
            if tr_cur.lower() in MANUAL_HOUSE_MAP:
                r["building_name"] = MANUAL_HOUSE_MAP[tr_cur.lower()]
                r["trade"] = ""
                row_changed = True
            elif re.match(
                r"^(?:\d+\s+)?[A-Z][A-Za-z'\-]+(?:\s+[A-Za-z'\-]+){0,3}\s+(?:House|Cottage|Villa|View|Wharf)$",
                tr_cur,
            ) and not re.search(r"\b(?:boarding|lodging|eating|refreshment|public|coffee|club|custom|watch|mission|school|station|gas|bake|ware|work|ale|wine|beer|hotel|inn|tavern|office|store|shop|coal|iron|timber|patent)\b", tr_cur, re.I):
                r["building_name"] = tr_cur
                r["trade"] = ""
                row_changed = True
            elif known_buildings and tr_cur.lower() in known_buildings:
                r["building_name"] = tr_cur
                r["trade"] = ""
                row_changed = True
            elif known_buildings and "," in tr_cur:
                left, right = [x.strip() for x in tr_cur.rsplit(",", 1)]
                if right.lower() in MANUAL_HOUSE_MAP:
                    r["building_name"] = MANUAL_HOUSE_MAP[right.lower()]
                    r["trade"] = left
                    row_changed = True
                elif right.lower() in known_buildings and left and not re.search(r"\b(?:and|at|for|to|of)$", left, re.I):
                    r["building_name"] = right
                    r["trade"] = left
                    row_changed = True

        # Split "<Company> & Co., <Trade>" in trade (e.g. "Mordey | Carney & Co., Ltd., engineers...")
        sur_cur = (r.get("surname") or "").strip()
        fore_cur = (r.get("forename") or "").strip()
        tr_cur_co = (r.get("trade") or "").strip()
        if sur_cur and not fore_cur and tr_cur_co:
            m_co_tr = re.match(r"^([A-Z][A-Za-z'\-\s&]+?&\s*(?:Co\.?,?(?:\s*Ltd\.?)?|Sons?)),\s+(.+)$", tr_cur_co)
            if m_co_tr:
                r["surname"] = f"{sur_cur}, {m_co_tr.group(1).strip()}"
                r["trade"] = m_co_tr.group(2).strip()
                sur_cur = r["surname"]
                tr_cur_co = r["trade"]
                row_changed = True

        # Merge company suffix stranded in trade (e.g. "Guest | Keen & Nettlefold, Ltd", "Risca wharf Watts | Watts and Co.")
        sur_cur = (r.get("surname") or "").strip()
        fore_cur = (r.get("forename") or "").strip()
        tr_cur_co = (r.get("trade") or "").strip()
        if sur_cur and not fore_cur and tr_cur_co and re.search(r"(?:\bCo\.?,?\s*Ltd\.?|\bLtd\.?|\bLimited|\band\s+Co\.?|&\s*Co\.?)$", tr_cur_co) and not re.search(r"\b(?:merchants?|dealers?|builders?|engineers?|grocers?|drapers?|chemists?|printers?|brewers?|agents?|brokers?|proprietors?)\b", tr_cur_co, re.I):
            r["surname"] = f"{sur_cur}, {tr_cur_co}"
            r["trade"] = ""
            row_changed = True

        # Fix 1904 numeric-surname house leaks
        if (r.get("year") or "").strip() == "1904":
            st04 = r.get("street") or ""
            s04 = (r.get("surname") or "").strip()
            t04 = (r.get("trade") or "").strip()
            if st04 == "Clifton Road" and s04 == "1" and t04 == "Pant-yr-Eos Cottage Jones Edward":
                r["building_name"], r["surname"], r["forename"], r["trade"] = "1 Pant-yr-Eos Cottage", "Jones", "Edward", ""
                row_changed = True
            elif st04 == "Commercial Road" and s04 == "91 & 92" and t04 == "American House Basham J, draper & milliner":
                r["house_number"], r["building_name"], r["surname"], r["forename"], r["trade"] = "90-92", "American House", "Basham", "J.", "Draper & Milliner"
                row_changed = True
            elif st04 == "Fairoak Avenue" and s04 == "1" and t04 == "Torquay Villas Clarke The Misses":
                r["building_name"], r["surname"], r["forename"], r["trade"] = "1 Torquay Villas", "Clarke", "The Misses", ""
                row_changed = True
            elif st04 == "Godfrey Road" and s04 == "2" and t04 == "St Ia Villa Prestidge Miss":
                r["building_name"], r["surname"], r["forename"], r["trade"] = "2 St Ia Villa", "Prestidge", "Miss", ""
                row_changed = True

        # Un-reverse "Surname INITIALS" when forename is empty (946 rows in 1904, e.g. "Prosser AS" -> "Prosser | A. S.")
        sur_ri = (r.get("surname") or "").strip()
        fore_ri = (r.get("forename") or "").strip()
        if not fore_ri and sur_ri:
            m_ri = re.match(r"^([A-Z][a-z'\-]+)\s+([A-Z]{1,3})$", sur_ri)
            if m_ri and m_ri.group(1) not in {"No", "Lot", "Plot", "Flat", "Room", "Unit", "Ward", "St", "Mt"} and m_ri.group(2) not in {"II", "III", "IV", "VI", "JP", "MD", "BA", "MA", "RN", "GPO", "GWR", "HMS", "LTD", "CO", "PLC", "YMCA", "YWCA"}:
                r["surname"] = m_ri.group(1)
                r["forename"] = ".".join(m_ri.group(2)) + "."
                row_changed = True

        # Expand abbreviated forename tokens site-wide (e.g. Saml -> Samuel, Benj -> Benjamin, Jas -> James, Geo -> George)
        fore_exp = (r.get("forename") or "").strip()
        if fore_exp:
            toks_f = fore_exp.split()
            new_toks_f = []
            f_changed = False
            for tok in toks_f:
                key_f = tok.strip().rstrip(".,").lower()
                if key_f in FORENAME_ABBREV_MAP:
                    new_toks_f.append(FORENAME_ABBREV_MAP[key_f])
                    f_changed = True
                else:
                    new_toks_f.append(tok)
            if f_changed:
                r["forename"] = " ".join(new_toks_f)
                row_changed = True

        # Strip escaped "\," in trade (CSV artifact like "Auctioneer\, House Agent")
        if "\\," in (r.get("trade") or ""):
            r["trade"] = r["trade"].replace("\\,", ",")
            row_changed = True

        # Phase 1 & Phase 2: strip Ltd./Limited and leaked forenames/initials/titles from trade
        if clean_ltd_and_forename_leaks(r):
            row_changed = True

        # Phase 3: floors/rooms, bracketed OCR noise, and "<Forename> do."
        if clean_phase3_floors_brackets_tel(r):
            row_changed = True

        # Phase 4: post-nominal degrees, comma-initials, suffixes, Cox shifts, grid refs
        if clean_phase4_short_tokens_and_grid(r):
            row_changed = True

        # Strip trailing parenthesized room/suite/hour numbers (e.g. "solicitor (7-8)")
        if clean_parenthesized_numbers(r):
            row_changed = True

        # Strip verified-trade trailing noise and normalize semicolon-separated real trades
        if clean_verified_prefix_and_semicolons(r):
            row_changed = True

        # Fix 1: forename stuck in trade while forename is blank (e.g. "Foy | '' | Jabez Wm.")
        sur_f1 = (r.get("surname") or "").strip()
        fore_f1 = (r.get("forename") or "").strip()
        tr_f1 = (r.get("trade") or "").strip()
        if sur_f1 and not fore_f1 and tr_f1 and tr_f1.lower() not in _get_verified_lower():
            toks_f1 = [t.strip(".,").lower() for t in tr_f1.split() if t.strip(".,")]
            if toks_f1 and all((t in _ALL_FORENAME_TOKENS or (len(t) == 1 and t.isalpha())) for t in toks_f1):
                expanded_toks = [
                    FORENAME_ABBREV_MAP.get(tok.strip(".,").lower(), tok)
                    for tok in tr_f1.split()
                ]
                r["forename"] = " ".join(expanded_toks)
                r["trade"] = ""
                row_changed = True

        # Fix 2: swapped surname/forename (e.g. "sur='David', fore='Richards'" -> "sur='Richards', fore='David'")
        sur_f2 = (r.get("surname") or "").strip()
        fore_f2 = (r.get("forename") or "").strip()
        if (
            sur_f2
            and fore_f2
            and sur_f2.lower() in _STRICT_SWAP_FORENAMES
            and known_surnames
            and fore_f2.lower() in known_surnames
            and fore_f2.lower() not in _ALL_FORENAME_TOKENS
        ):
            r["surname"], r["forename"] = fore_f2, sur_f2
            row_changed = True

        # Split "<Trade>, <Forename/Initials>" when forename is empty (58 rows in 1894 + 33 elsewhere)
        if not (r.get("forename") or "").strip() and (r.get("surname") or "").strip():
            tr_tf = (r.get("trade") or "").strip()
            m_tf = re.match(
                r"^(.+?),\s+((?:[A-Z]\.?\s*){1,3}|(?:Mrs\.?|Mr\.?|Miss|Rev\.?|Dr\.?|Geo\.?|Chas\.?|Wm\.?|Hy\.?|Thos\.?|Jas\.?|Saml\.?|Edwd\.?|Richd\.?|Robt\.?|Jos\.?|Fredk\.?|Jno\.?|John|James|William|George|Henry|Thomas|Charles|Edward|Richard|Robert|Joseph|Samuel|Daniel|David|Andrew|Alfred|Arthur|Albert|Frederick|Walter|Ernest|Frank|Harry|Edwin|Herbert|Benjamin|Stephen|Evan|Morgan|Elizabeth|Mary|Ann|Sarah|Jane|Margaret|Ellen|Hannah|Harriet|Alice|Emma|Louisa|Eliza|Clara|Emily|Charlotte|Catherine)(?:\s+[A-Z]\.?)?)$",
                tr_tf,
            )
            if m_tf:
                tail_tf = m_tf.group(2).strip()
                if not re.match(r"^(?:G\.?\s*W\.?\s*R|G\.?\s*P\.?\s*O|P\.?\s*O|P\.?\s*C|C\.?\s*E|J\.?\s*P|M\.?\s*D|B\.?\s*A|M\.?\s*A|R\.?\s*N|L\.?\s*M\.?\s*S|U\.?\s*S\.?\s*A|H\.?\s*M\.?\s*C|Ltd|Co)\.?$", tail_tf, re.I):
                    left_tf = m_tf.group(1).strip()
                    if left_tf == "T. Dyne" and (r.get("surname") or "").strip() == "Steel":
                        pass
                    else:
                        toks_tf = [_expand_forename_token(tok) for tok in tail_tf.split()]
                        r["forename"] = " ".join(toks_tf)
                        r["trade"] = fix_trade(left_tf)
                        row_changed = True

        # Move "the Misses" / clean "Misses" from trade into forename
        tr_ms = (r.get("trade") or "").strip()
        if tr_ms == "the Misses":
            if (r.get("surname") or "").strip() == "Harry" and (r.get("forename") or "").strip() == "& Wood":
                r["surname"] = "Harry & Wood"
            r["forename"] = "The Misses"
            r["trade"] = ""
            row_changed = True
        elif tr_ms == "Misses":
            sur_ms = (r.get("surname") or "").strip()
            fore_ms = (r.get("forename") or "").strip()
            if sur_ms == "Beak and Poole" and fore_ms in ("", "&"):
                r["forename"] = "Misses"
                r["trade"] = ""
                row_changed = True
            elif fore_ms == "Pearce & James" and not sur_ms:
                r["surname"] = "Pearce & James"
                r["forename"] = "Misses"
                r["trade"] = ""
                row_changed = True
            elif sur_ms == "Pearce & James" and not fore_ms:
                r["forename"] = "Misses"
                r["trade"] = ""
                row_changed = True
            elif sur_ms == "Illes" and fore_ms == "L. & M.":
                r["forename"] = "Misses L. & M."
                r["trade"] = ""
                row_changed = True

        # Restore surname "Adams" pushed into trade (7 shifted rows)
        if (r.get("trade") or "").strip() == "Adams":
            bldg_ad = (r.get("building_name") or "").strip()
            sur_ad = (r.get("surname") or "").strip()
            fore_ad = (r.get("forename") or "").strip()
            if fore_ad == "Bryntirion v" and sur_ad == "John Hy.":
                r["building_name"] = "Bryntirion Villa"
                r["forename"] = "John Henry"
                r["surname"] = "Adams"
                r["trade"] = ""
                row_changed = True
            elif bldg_ad == "Fern" and sur_ad == "cottage" and fore_ad == "G. W.":
                r["building_name"] = "Fern Cottage"
                r["forename"] = "G. W."
                r["surname"] = "Adams"
                r["trade"] = ""
                row_changed = True
            elif bldg_ad == "Netherton Villa" and sur_ad == "Netherton villa" and fore_ad == "J.":
                r["forename"] = "J."
                r["surname"] = "Adams"
                r["trade"] = ""
                row_changed = True
            elif sur_ad == "Mayfield" and fore_ad == "Harry":
                r["building_name"] = "Mayfield"
                r["forename"] = "Harry"
                r["surname"] = "Adams"
                r["trade"] = ""
                row_changed = True
            elif sur_ad == "John" and fore_ad == "Henry":
                r["forename"] = "John Henry"
                r["surname"] = "Adams"
                r["trade"] = ""
                row_changed = True
            elif sur_ad == "H." and fore_ad == "Lwr St. Julians":
                r["building_name"] = "Lower St. Julians"
                r["forename"] = "H."
                r["surname"] = "Adams"
                r["trade"] = ""
                row_changed = True
            elif sur_ad == "J. H." and fore_ad == "Wyecroft":
                r["building_name"] = "Wyecroft"
                r["forename"] = "J. H."
                r["surname"] = "Adams"
                r["trade"] = ""
                row_changed = True

        # Restore unambiguous surnames pushed into trade by column shifts
        tr_st = (r.get("trade") or "").strip()
        if tr_st.lower() in _SAFE_SHIFTED_SURNAMES:
            bldg_st = (r.get("building_name") or "").strip()
            sur_st = (r.get("surname") or "").strip()
            fore_st = (r.get("forename") or "").strip()
            if _SHIFT_HOUSE_END_RE.search(sur_st) or sur_st.lower() in MANUAL_HOUSE_MAP:
                if not bldg_st:
                    r["building_name"] = _expand_house_abbrev(sur_st)
                elif bldg_st.lower() in ("hotel", "inn") and sur_st.lower() not in bldg_st.lower():
                    r["building_name"] = f"{sur_st} {bldg_st}"
                r["surname"] = tr_st
                r["trade"] = ""
                row_changed = True
            elif (_SHIFT_HOUSE_END_RE.search(fore_st) or fore_st.lower() in MANUAL_HOUSE_MAP) and _is_shift_forename(sur_st):
                if not bldg_st:
                    r["building_name"] = _expand_house_abbrev(fore_st)
                r["forename"] = sur_st
                r["surname"] = tr_st
                r["trade"] = ""
                row_changed = True
            elif _is_shift_forename(sur_st) and (fore_st in ("Mrs", "Mrs.", "Miss", ".") or not fore_st or _is_shift_forename(fore_st)):
                if sur_st.upper().replace(".", "") == "JP":
                    r["surname"] = tr_st
                    r["trade"] = "J.P."
                elif sur_st.rstrip(".") in ("Mrs", "Miss") and fore_st and fore_st != ".":
                    r["forename"] = f"{sur_st.rstrip('.')}. {fore_st}" if sur_st.rstrip(".") == "Mrs" else f"Miss {fore_st}"
                    r["surname"] = tr_st
                    r["trade"] = ""
                elif fore_st.rstrip(".") in ("Mrs", "Miss"):
                    r["forename"] = f"{fore_st.rstrip('.')}. {sur_st}" if fore_st.rstrip(".") == "Mrs" else f"Miss {sur_st}"
                    r["surname"] = tr_st
                    r["trade"] = ""
                elif fore_st in ("", "."):
                    r["forename"] = sur_st
                    r["surname"] = tr_st
                    r["trade"] = ""
                else:
                    if fore_st.lower().startswith(sur_st.rstrip(".").lower()) or sur_st.rstrip(".").lower() == "wm" and fore_st.lower() == "william":
                        pass
                    elif re.match(r"^[A-Z]\.?$", fore_st) and re.match(r"^[A-Z]\.?$", sur_st):
                        r["forename"] = f"{fore_st.rstrip('.')}. {sur_st.rstrip('.')}."
                    r["surname"] = tr_st
                    r["trade"] = ""
                row_changed = True

        # Fix 1914 3-column house-name shifts (Fields Road 15/39, Eveswell Park)
        if (r.get("year") or "").strip() == "1914":
            st14 = r.get("street") or ""
            hn14 = (r.get("house_number") or "").strip()
            s14 = (r.get("surname") or "").strip()
            f14 = (r.get("forename") or "").strip()
            t14 = (r.get("trade") or "").strip()
            if st14 == "Fields Road" and hn14 == "15" and s14 == "Arthur" and f14 == "Leighton" and t14 == "Stevens":
                r["building_name"], r["surname"], r["forename"], r["trade"] = "Leighton", "Stevens", "Arthur", ""
                row_changed = True
            elif st14 == "Fields Road" and hn14 == "39" and s14 == "Charles" and f14 == "Elmhurst" and t14 == "Brown":
                r["building_name"], r["surname"], r["forename"], r["trade"] = "Elmhurst", "Brown", "Charles", ""
                row_changed = True
            elif st14 == "Eveswell Park" and s14 == "George" and f14 == "Elstow" and t14 == "Hussey":
                r["building_name"], r["surname"], r["forename"], r["trade"] = "Elstow", "Hussey", "George", ""
                row_changed = True

        # Fix 1897 column-shifted rows where terrace/house name shifted into surname/forename and "No., Surname, Forename[, Trade]" landed in trade
        if (r.get("year") or "").strip() == "1897":
            hn97 = (r.get("house_number") or "").strip()
            bn97 = (r.get("building_name") or "").strip()
            s97 = (r.get("surname") or "").strip()
            f97 = (r.get("forename") or "").strip()
            t97 = (r.get("trade") or "").strip()
            m97 = re.match(r"^(\d+[A-Za-z]?(?:\s*[-–/]\s*\d+)?),\s*([A-Z].*)$", t97)
            if not hn97 and m97:
                num97 = m97.group(1).strip()
                parts97 = [p.strip() for p in m97.group(2).split(",") if p.strip()]
                if parts97:
                    bname97 = f"{f97} ({s97})" if (s97 and f97) else (f97 or s97)
                    sur97 = parts97[0]
                    cred_set = {"JP", "J.P.", "MD", "M.D.", "MSA", "M.S.A.", "BA", "B.A."}
                    fore_list = []
                    trade_list = []
                    for idx97, p97 in enumerate(parts97[1:]):
                        if idx97 == 0 or p97.upper() in cred_set:
                            fore_list.append(p97)
                        else:
                            trade_list.append(p97)
                    if bn97 in {"Miss", "Mrs", "Mr"} and (not fore_list or not fore_list[0].startswith(bn97)):
                        fore_list.insert(0, bn97)
                    r["house_number"] = num97
                    r["building_name"] = bname97
                    r["surname"] = sur97
                    r["forename"] = ", ".join(fore_list)
                    r["trade"] = fix_trade(", ".join(trade_list)) if trade_list else ""
                    row_changed = True
            elif not hn97 and s97 and f97 and re.search(r"\b(?:Rd|Road|Park|Terrace|Lane|Gardens|Place)\b", s97, re.I) and re.search(r"\b(?:House|Villa|Cottage|Mount|View)\b", f97, re.I):
                m97_no_num = re.match(r"^([A-Z][A-Za-z'’-]+),\s*(.+)$", t97)
                if m97_no_num:
                    parts97 = [p.strip() for p in t97.split(",") if p.strip()]
                    r["building_name"] = f"{f97} ({s97})"
                    r["surname"] = parts97[0]
                    if len(parts97) >= 3:
                        r["forename"] = ", ".join(parts97[1:-1])
                        r["trade"] = fix_trade(parts97[-1])
                    else:
                        r["forename"] = parts97[1] if len(parts97) > 1 else ""
                        r["trade"] = ""
                    row_changed = True
            elif not hn97 and s97 and f97 and re.match(r"^\d+[A-Za-z]?$", f97) and re.match(r"^[A-Z][A-Za-z'\-]+,\s*[A-Za-z\.]+$", t97):
                sur_p, fore_p = [x.strip() for x in t97.split(",", 1)]
                r["house_number"] = f97
                r["building_name"] = f"{bn97} ({s97})".strip() if bn97 else s97
                r["surname"] = sur_p
                r["forename"] = ".".join(fore_p) + "." if re.match(r"^[A-Z]{1,3}$", fore_p) else _expand_forename_token(fore_p)
                r["trade"] = ""
                row_changed = True
            elif not hn97 and s97 and f97 and (
                s97 in {"Somerton Lane", "Brickyard Rd", "West Side", "London Wharf", "Cambrian Chambers", "Town Hall Chambers", "Courtybella", "The Gaer", "The Oaks", "8 to 10"}
                or re.search(r"\b(?:Buildings|Terrace|Lane|Chambers|Wharf|Villas?|Hollies|View)\b", s97, re.I)
            ):
                if f97 in {"Black Horse", "King of Prussia"} and "," in t97:
                    sur_p, fore_p = [x.strip() for x in t97.split(",", 1)]
                    r["building_name"] = f"{f97} ({s97})"
                    r["surname"] = sur_p
                    r["forename"] = ".".join(fore_p) + "." if re.match(r"^[A-Z]{1,3}$", fore_p) else _expand_forename_token(fore_p)
                    r["trade"] = ""
                    row_changed = True
                else:
                    m97_ft = re.match(r"^([A-Za-z][A-Za-z'\-]*),\s*(.+)$", t97)
                    if m97_ft and m97_ft.group(1).lower() not in {"proprietor", "manager", "caretaker", "agent", "master", "mistress", "clerk", "superintendent", "foreman"}:
                        tok_f97, rest_t97 = m97_ft.group(1).strip(), m97_ft.group(2).strip()
                        r["building_name"] = f"{bn97}, {s97}".strip(", ") if bn97 else s97
                        occ_parts = f97.split()
                        if len(occ_parts) == 2 and occ_parts[1] not in {"Bros", "Ltd"}:
                            r["surname"] = occ_parts[0]
                            base_fore = occ_parts[1]
                        else:
                            r["surname"] = f97
                            base_fore = ""
                        if tok_f97.lower() != "ward":
                            tok_exp = ".".join(tok_f97) + "." if re.match(r"^[A-Z]{1,3}$", tok_f97) else _expand_forename_token(tok_f97)
                            r["forename"] = f"{base_fore} {tok_exp}".strip() if base_fore else tok_exp
                        else:
                            r["forename"] = base_fore
                        if rest_t97.upper() == "JP":
                            r["forename"] = f"{r['forename']}, J.P.".strip(", ")
                            r["trade"] = ""
                        else:
                            r["trade"] = fix_trade(rest_t97)
                        row_changed = True
        elif (r.get("year") or "").strip() == "1900" and (r.get("trade") or "").strip() == "1, S. Mark's View":
            r["trade"] = ""
            row_changed = True

        # Fix site-wide trailing suffixes in forename (e.g. "Latch | Thomas, jun." -> "Latch, Jun. | Thomas")
        sur_suf = (r.get("surname") or "").strip()
        fore_suf = (r.get("forename") or "").strip()
        if sur_suf and fore_suf:
            m_suf = re.search(r"[,;\s]+\b(junr?\.?|jr\.?|senr?\.?|sr\.?)\s*$", fore_suf, re.I)
            if m_suf:
                suf_raw = m_suf.group(1).lower().rstrip(".")
                suf_norm = "Sen." if suf_raw.startswith(("sen", "sr")) else "Jun."
                new_fore = fore_suf[:m_suf.start()].strip().rstrip(",;")
                if not re.search(r"\b(?:junr?\.?|jr\.?|senr?\.?|sr\.?)$", sur_suf, re.I):
                    r["surname"] = f"{sur_suf.rstrip(',')}, {suf_norm}"
                r["forename"] = new_fore
                row_changed = True

        # Drop standalone "[Right Hand Side.]" / "[Left Hand Side.]" divider rows site-wide
        if re.match(r"^\[?(?:right|left)\s+hand\s+side\.?\]?$", (r.get("surname") or r.get("forename") or "").strip(), re.I):
            if not (r.get("house_number") or "").strip() and not (r.get("trade") or "").strip():
                dropped += 1
                continue

        # Clear standalone "(Return.)" / "(return)" from resident trades site-wide
        if re.match(r"^\(?return\.?\)?$", (r.get("trade") or "").strip(), re.I):
            if (r.get("surname") or "").strip() or (r.get("forename") or "").strip() or (r.get("building_name") or "").strip():
                r["trade"] = ""
                row_changed = True
            else:
                dropped += 1
                continue

        # Fix duplicate surname in forename (e.g. "Todd | Todd, Mrs. Ann" -> "Todd | Mrs. Ann")
        sur_dup = (r.get("surname") or "").strip()
        fore_dup = (r.get("forename") or "").strip()
        if sur_dup and fore_dup and fore_dup.lower().startswith(sur_dup.lower() + ","):
            r["forename"] = fore_dup[len(sur_dup) + 1:].strip()
            row_changed = True

        # Fix "<Forename>, <Trade>" in forename (e.g. "Mrs Jane, widow", "H. A., smith", "C. P., grocer")
        fore_tr = (r.get("forename") or "").strip()
        if fore_tr and not (r.get("trade") or "").strip():
            m_ft2 = re.match(
                r"^(.+?),\s*(widow|smith|grocer|butcher|baker|tailor|draper|carpenter|builder|clerk|labourer|merchant|solicitor|surgeon|agent)$",
                fore_tr,
                re.I,
            )
            if m_ft2:
                r["forename"] = m_ft2.group(1).strip()
                r["trade"] = m_ft2.group(2).strip().capitalize()
                row_changed = True

        # Fix lowercase trade in surname + "Surname, Forename" in forename (e.g. "beer retailer | Lewis, Mrs. Ann")
        sur_lt = (r.get("surname") or "").strip()
        fore_lt = (r.get("forename") or "").strip()
        if sur_lt and sur_lt.islower() and not (r.get("trade") or "").strip() and fore_lt:
            if (sur_lt, fore_lt) == ("beer retailer", "Lewis, Mrs. Ann"):
                r["surname"], r["forename"], r["trade"] = "Lewis", "Mrs. Ann", "Beer Retailer"
                row_changed = True
            elif (sur_lt, fore_lt) == ("shopkeeper", "Hill T. B.,"):
                r["surname"], r["forename"], r["trade"] = "Hill", "T. B.", "Shopkeeper"
                row_changed = True
            elif (sur_lt, fore_lt) == ("fruiterer", "A., Orchard"):
                r["surname"], r["forename"], r["trade"] = "Orchard", "A.", "Fruiterer"
                row_changed = True
            elif (sur_lt, fore_lt) == ("colliery proprietor", "J. E., Thomas"):
                r["surname"], r["forename"], r["trade"] = "Thomas", "J. E.", "Colliery Proprietor"
                row_changed = True

        # Fix Step-2 fore_title_or_suffix_comma: move ", J.P." / ", M.D., J.P." / ", M.P.S." from forename onto surname
        sur_jp = (r.get("surname") or "").strip()
        fore_jp = (r.get("forename") or "").strip()
        if sur_jp and fore_jp:
            m_jp = re.search(r",\s*((?:M\.D\.,\s*)?J\.P\.|M\.P\.S\.)$", fore_jp, re.I)
            if m_jp:
                suf_jp = m_jp.group(1).strip()
                r["forename"] = fore_jp[:m_jp.start()].strip().rstrip(",")
                if suf_jp.lower() not in sur_jp.lower():
                    r["surname"] = f"{sur_jp.rstrip(',')}, {suf_jp}"
                row_changed = True
            elif fore_jp in {"Miss CE,", "Rev MD,"}:
                r["forename"] = "Miss C. E." if fore_jp == "Miss CE," else "Rev. M.D."
                row_changed = True
            elif fore_jp in {"Morgan, agent", "John, agent"} and not (r.get("trade") or "").strip():
                r["forename"] = fore_jp.split(",")[0].strip()
                r["trade"] = "Agent"
                row_changed = True

        # Fix Step-1 structural anomalies (FORE_IN_TR & BLDG_IS_SUR)
        bldg_st1 = (r.get("building_name") or "").strip()
        sur_st1 = (r.get("surname") or "").strip()
        fore_st1 = (r.get("forename") or "").strip()
        tr_st1 = (r.get("trade") or "").strip()
        if sur_st1 and not fore_st1 and tr_st1:
            # Remove House./Cottage. artifact between forename and trade (e.g. "William House., accountant", "Miss Cottage., florist")
            m_hc = re.match(r"^([A-Z][A-Za-z'\.\-\s]+?)\s+(?:House|Cottage)\.?,\s*(.+)$", tr_st1)
            if m_hc:
                r["forename"] = m_hc.group(1).strip()
                r["trade"] = m_hc.group(2).strip()
                row_changed = True
            elif tr_st1 == "Harry House stlwkr":
                r["forename"], r["trade"] = "Harry", "Steelworker"
                row_changed = True
            elif (sur_st1, tr_st1) in {
                ("Edwards", "Lewis Tailor and Draper"),
                ("Brook", "Jos. C. master"),
                ("Rees", "Rev. W. (S. Mark's)"),
                ("May", "Lewis Jas., Insurance agent"),
                ("Viner", "Henry Allen"),
                ("Pitt", "John Stuart"),
                ("Bailey", "Walter Morgans"),
                ("Dawson", "Robt. musician"),
                ("Taylor", "Jos. hairdresser"),
                ("Church", "Thomas A., do"),
                ("Jenkins", "Henry West"),
                ("Rowles", "William Theo."),
                ("Hall", "Arthur Berkley, clerk"),
                ("Pomroy", "Richard Lewis"),
                ("Weston", "Henry tailor"),
                ("Woodgates", "James Wm. house furnisher"),
                ("Morgan", "John Bright"),
                ("West", "Fredk. Jas."),
                ("Homfray", "Arthur Vincent"),
                ("Grant", "Herbert F. Labourer"),
                ("Pitman", "Ernest Alf. Iron Worker"),
                ("Rogerson", "Benj. V., Jabr."),
                ("Jarman", "Robert G. carp'r."),
                ("Green", "Rev. T. M. (presbytn)."),
                ("Sayer", "Robert Cooke"),
                ("Bown", "Joseph P. carpenter"),
            }:
                if tr_st1 in {"Henry Allen", "John Stuart", "Walter Morgans", "Henry West", "William Theo.", "Richard Lewis", "John Bright", "Fredk. Jas.", "Arthur Vincent", "Robert Cooke"}:
                    r["forename"] = tr_st1.replace("Fredk. Jas.", "Frederick James")
                    r["trade"] = ""
                else:
                    # Split "<Forename>[,] <Trade>"
                    m_ft = re.match(r"^(Rev\.\s+[A-Z]\.(?:\s*[A-Z]\.)?|[A-Z][a-z'\.]+\s+[A-Z][a-z'\.]+|[A-Z][a-z'\.]+),?\s+(.+)$", tr_st1)
                    if m_ft:
                        f_part, t_part = m_ft.group(1).strip().rstrip(","), m_ft.group(2).strip()
                        f_part = f_part.replace("Jos.", "Joseph").replace("Robt.", "Robert").replace("Jas.", "James").replace("Wm.", "William").replace("Alf.", "Alfred").replace("Benj.", "Benjamin")
                        r["forename"], r["trade"] = f_part, t_part
                row_changed = True
        if bldg_st1 == "Carlton Chambers" and sur_st1 == "Geo. & Co." and tr_st1.startswith("Jones,"):
            r["surname"], r["trade"] = "Jones, Geo. & Co.", "Iron and Metal Merchants"
            row_changed = True
        elif bldg_st1 == "Carlton Chambers" and sur_st1 == "Walter and Co." and tr_st1.startswith("Meacock,"):
            r["surname"], r["trade"] = "Meacock, Walter and Co.", "Chartered Accountants"
            row_changed = True
        elif bldg_st1 == "Warehouse" and sur_st1 == "Wm. & Co. Ltd." and tr_st1 == "Evans":
            r["surname"], r["trade"] = "Evans, Wm. & Co. Ltd.", ""
            row_changed = True

        # Fix safe Tier-1 reversals & "Mrs"/"Mrs." in surname with single-word forename
        sur_r1 = (r.get("surname") or "").strip()
        fore_r1 = (r.get("forename") or "").strip()
        if sur_r1 and fore_r1:
            if sur_r1.lower() in {"mrs", "mrs.", "miss"} and re.match(r"^[A-Z][a-z'\-]+$", fore_r1):
                r["surname"] = fore_r1
                r["forename"] = "Mrs." if sur_r1.lower().startswith("mrs") else "Miss"
                row_changed = True
            elif (sur_r1, fore_r1) in {
                ("Eliza", "Douglas"),
                ("Mrs. R. J.", "Chambers"),
                ("A. E.", "Chambers"),
                ("Mrs. E.", "Church"),
                ("A.", "Chambers"),
                ("Jos.", "Wallace"),
                ("Mrs. Emily", "Ostler"),
                ("Edward", "Ostler"),
            }:
                r["surname"], r["forename"] = fore_r1, sur_r1
                row_changed = True

        # Split "<Forename/Title>, <Surname>" and "<Surname>, Mrs./Miss" stuck in surname when forename is empty
        sur_c = (r.get("surname") or "").strip()
        fore_c = (r.get("forename") or "").strip()
        if sur_c and not fore_c and "," in sur_c and not re.search(r"\b(?:&|and|co\.?|ltd\.?|bros\.?|sons?)\b", sur_c, re.I):
            m_fs = re.match(
                r"^(Mrs?\.?(?:\s+[A-Za-z\.]+)*|Miss(?:\s+[A-Za-z\.]+)*|Saml\.?|Jno\.?|Wm\.?|Thos\.?|Geo\.?|Chas\.?|Hy\.?|Jas\.?|Edwd\.?|Richd\.?|Dd\.?),\s*([A-Z][A-Za-z'\-]+)$",
                sur_c,
            )
            m_sm = re.match(r"^([A-Z][A-Za-z'\-]+),\s*(Mrs?\.?|Miss)$", sur_c)
            if m_fs:
                f_raw, s_raw = m_fs.group(1).strip(), m_fs.group(2).strip()
                f_key = f_raw.rstrip(".").lower()
                r["forename"] = FORENAME_ABBREV_MAP.get(f_key, f_raw)
                r["surname"] = s_raw
                row_changed = True
            elif m_sm:
                r["surname"] = m_sm.group(1).strip()
                r["forename"] = "Mrs." if m_sm.group(2).lower().startswith("mrs") else "Miss"
                row_changed = True
            elif (r.get("trade") or "").strip().lower() == "tavern & public house" and not (r.get("building_name") or "").strip():
                m_pub = re.match(r"^([^,]+),\s*([A-Z][A-Za-z'\.\-\s]+?)\s+([A-Z][A-Za-z'\-]+)$", sur_c)
                if m_pub:
                    r["building_name"] = m_pub.group(1).strip()
                    r["forename"] = m_pub.group(2).strip()
                    r["surname"] = m_pub.group(3).strip()
                    row_changed = True

        # Drop "From | Hill st. to Park st." / "From | West side Town Dock to Castle street." boundary rows
        if (r.get("surname") or "").strip() == "From" and not (r.get("forename") or "").strip() and re.search(r"\bto\s+.+\b(?:st\.?|street|road)\.?$", (r.get("trade") or "").strip(), re.I):
            dropped += 1
            continue

        # Split 1905 unsplit "<Surname> <Initials/Abbrev> <lowercase trade>" in surname
        if (r.get("year") or "").strip() == "1905":
            sur_05 = (r.get("surname") or "").strip()
            fore_05 = (r.get("forename") or "").strip()
            tr_05_raw = (r.get("trade") or "").strip()
            if sur_05 and not fore_05 and not tr_05_raw:
                m_05_init = re.match(
                    r"^([A-Z][A-Za-z'\-]+)\s+((?:[A-Z]\.\s*){1,3})([a-z].+)$",
                    sur_05,
                )
                m_05_abbr = re.match(
                    r"^([A-Z][A-Za-z'\-]+)\s+((?:Rbt|Alfd|Danl|Thos|Wm|Geo|Chas|Hy|Jas|Saml|Edwd|Richd|Jno|Fred|Arth|Herb|Walt)\.(?:\s*[A-Z]\.)?|Mrs?\.?|Miss)\s+([a-z].+)$",
                    sur_05,
                )
                if m_05_init:
                    r["surname"] = m_05_init.group(1).strip()
                    r["forename"] = m_05_init.group(2).strip()
                    r["trade"] = fix_trade(m_05_init.group(3).strip())
                    row_changed = True
                elif m_05_abbr:
                    r["surname"] = m_05_abbr.group(1).strip()
                    f_tok = m_05_abbr.group(2).strip()
                    f_map = {"Rbt.": "Robert", "Alfd.": "Alfred", "Danl.": "Daniel", "Fred.": "Frederick", "Arth.": "Arthur", "Herb.": "Herbert", "Walt.": "Walter"}
                    r["forename"] = f_map.get(f_tok, FORENAME_ABBREV_MAP.get(f_tok.rstrip(".").lower(), f_tok))
                    r["trade"] = fix_trade(m_05_abbr.group(3).strip())
                    row_changed = True
                elif sur_05 == "House void":
                    r["surname"], r["trade"] = "", "Void"
                    row_changed = True
                elif sur_05.lower().startswith("here is ") or sur_05.lower().endswith("towards river."):
                    dropped += 1
                    continue
            elif sur_05 in {"Prom", "East side"} and re.search(r"(?:road|street)\.$", tr_05_raw, re.I):
                dropped += 1
                continue

        # Fix 1905 & site-wide J.P., <House> / M.A., <House/Trade> / trailing ", etc." / 1905 specifics
        tr_05 = (r.get("trade") or "").strip()
        if tr_05:
            # Leading "J.P., <rest>" or "M.A., <rest>" in trade
            m_jp_tr = re.match(r"^(J\.P\.|M\.A\.),\s*(.+)$", tr_05, re.I)
            if m_jp_tr:
                deg = m_jp_tr.group(1).upper()
                rest_deg = m_jp_tr.group(2).strip()
                sur_cur = (r.get("surname") or "").strip()
                if sur_cur and deg.lower() not in sur_cur.lower():
                    r["surname"] = f"{sur_cur.rstrip(',')}, {deg}"
                if rest_deg.lower() in {"solictr", "solicitor"}:
                    r["trade"] = "Solicitor"
                elif "," in rest_deg and not (r.get("building_name") or "").strip():
                    p1, p2 = [x.strip() for x in rest_deg.rsplit(",", 1)]
                    r["trade"] = p1
                    r["building_name"] = p2
                else:
                    if not (r.get("building_name") or "").strip():
                        r["building_name"] = rest_deg.replace("St. Marks", "St. Mark's").replace("St. Marys", "St. Mary's")
                    r["trade"] = ""
                row_changed = True
            elif tr_05 == "Rachel1" and (r.get("forename") or "").strip() == "Mrs.":
                r["forename"], r["trade"] = "Mrs. Rachel", ""
                row_changed = True
            elif tr_05 == "Spiingfield Lodge":
                if not (r.get("building_name") or "").strip():
                    r["building_name"] = "Springfield Lodge"
                r["trade"] = ""
                row_changed = True
            elif tr_05 == "pilot, Blmont":
                if not (r.get("building_name") or "").strip():
                    r["building_name"] = "Belmont"
                r["trade"] = "Pilot"
                row_changed = True
            elif tr_05 == "lime burner, Crossing kilns.":
                if not (r.get("building_name") or "").strip():
                    r["building_name"] = "Crossing Kilns"
                r["trade"] = "Lime Burner"
                row_changed = True
            elif tr_05 == "J. clerk" and (r.get("forename") or "").strip() == "Robt":
                r["forename"], r["trade"] = "Robert J.", "Clerk"
                row_changed = True
            elif tr_05 == "master (See Local Information)":
                r["trade"] = "Master"
                row_changed = True
            elif tr_05 in {"Redcliffe", "Holly hill", "Wilton", "Craiglea", "Cardynhm", "St, Issells", "St. Cleara", "St. Athans", "Mt. View", "Dalehurst", "Kelmscott", "Ivy dale", "1 St. Marks View", "2 St. Marks View", "1 St. Ia vil", "2 St. Ia vil", "St. Neots", "St. Aubyns", "St. Audries", "St. Petroe", "Mon. Abri", "Cranleigh", "Beechwood", "Heywood", "Angorfa", "Princes Head", "Riflemans Arms", "From evale", "Rhymney whf", "Ideal Tyre works"}:
                h_map = {
                    "Cardynhm": "Cardynham", "St, Issells": "St. Issells", "St. Cleara": "St. Clears",
                    "Mt. View": "Mount View", "Ivy dale": "Ivydale", "1 St. Ia vil": "1 St. Ia Villa",
                    "2 St. Ia vil": "2 St. Ia Villa", "Holly hill": "Holly Hill", "From evale": "Frome Vale",
                    "Rhymney whf": "Rhymney Wharf", "Ideal Tyre works": "Ideal Tyre Works",
                }
                if not (r.get("building_name") or "").strip():
                    r["building_name"] = h_map.get(tr_05, tr_05)
                r["trade"] = ""
                row_changed = True
            elif tr_05 in {"near Eveswell", "to Lysaghts Wks.", "Stow hill.", "Wyndham st., Marshes", "Austin Friars & Dock street.", "the Bridge.", "loading iron"} and (r.get("surname") or "").strip() in {"Off Chepstow rd", "Clarence pl", "Off Friars road", "From", "Commercial street", "The West side is used for dis. cargoes"}:
                dropped += 1
                continue
            elif tr_05 == "A. W. tobacconist" and (r.get("surname") or "").strip() == "Payne":
                r["forename"] = "A. W."
                r["trade"] = "Tobacconist"
                row_changed = True
            elif tr_05 == "mason Tyssul Cottage":
                if not (r.get("building_name") or "").strip():
                    r["building_name"] = "Tyssul Cottage"
                r["trade"] = "Mason"
                row_changed = True
            elif tr_05 == "schoolmstr Riverview":
                if not (r.get("building_name") or "").strip():
                    r["building_name"] = "Riverview"
                r["trade"] = "Schoolmaster"
                row_changed = True
            elif tr_05 == "mason Morgan G. monumental" and (r.get("surname") or "").strip() == "Turner":
                r["trade"] = "Mason & Monumental Mason (G. Morgan)"
                row_changed = True
            elif tr_05 == "shop Rogers William" and (r.get("surname") or "").strip() == "Mortensen":
                r["surname"] = "Mortensen (William Rogers)"
                r["trade"] = "Shopkeeper"
                row_changed = True
            elif tr_05 == "Iron, & Coal Cos Wharf" and (r.get("surname") or "").strip() == "Ebbw":
                r["building_name"] = "Ebbw Vale Steel, Iron & Coal Co.'s Wharf"
                r["surname"], r["forename"], r["trade"] = "", "", ""
                row_changed = True
            elif tr_05 == "pitwood" and "Victoria wharf" in (r.get("surname") or ""):
                r["building_name"] = "Victoria Wharf"
                r["surname"] = "Ebbw Vale Co."
                r["trade"] = "Iron Ore & Pitwood"
                row_changed = True
            elif tr_05 == "colliery proprors, Russells whf J. H. Jones, manager":
                r["building_name"] = "Russell's Wharf"
                r["surname"] = "Lancaster, Spier & Co., Ltd. (J. H. Jones, manager)"
                r["trade"] = "Colliery Proprietors"
                row_changed = True
            elif tr_05.startswith("India rubber, gutta percha, asbestos, & leather manufacturers & merchants"):
                r["trade"] = "India Rubber, Gutta Percha, Asbestos & Leather Manufacturers & Merchants"
                row_changed = True
            elif tr_05 == "Sons & Co.s Trading Co., Ltd., shipbrokers":
                r["surname"] = "Cory, Sons & Co.'s Trading Co., Ltd."
                r["trade"] = "Shipbrokers"
                row_changed = True
            elif tr_05 == "Glasgow" and "Wilks Thos. & Co." in (r.get("surname") or ""):
                r["surname"] = "Thos. Wilks & Co. (Agents for Wm. Robertson, Glasgow)"
                r["trade"] = "Ship & Insurance Brokers"
                row_changed = True
            elif tr_05 == "Wilson & Proctor, s. s. brokers":
                r["surname"] = "Hardy, Wilson & Proctor"
                r["trade"] = "Steamship Brokers"
                row_changed = True
            elif tr_05 == "coal merchants & ship brokers W. Blow, Agent":
                r["surname"] = "Lambert Brothers, Ltd. (W. Blow, agent)"
                r["trade"] = "Coal Merchants & Shipbrokers"
                row_changed = True
            elif tr_05.startswith("Watts. & Co., shipbrokers, coal exporters"):
                r["surname"] = "Watts, Watts & Co."
                r["trade"] = "Shipbrokers, Coal Exporters & General Merchants"
                row_changed = True
            elif tr_05 == "B.A. Shireland":
                sur_cur = (r.get("surname") or "").strip()
                if sur_cur and "b.a." not in sur_cur.lower():
                    r["surname"] = f"{sur_cur}, B.A."
                if not (r.get("building_name") or "").strip():
                    r["building_name"] = "Shireland"
                r["trade"] = ""
                row_changed = True
            elif tr_05 == "G.p.o. Ingleside":
                if not (r.get("building_name") or "").strip():
                    r["building_name"] = "Ingleside"
                r["trade"] = "G.P.O."
                row_changed = True
            elif tr_05 == "H. Davies, Ltd., proptrs.":
                r["surname"] = f"{r.get('surname', '').strip()} H. Davies, Ltd.".strip()
                r["trade"] = "Proprietors"
                row_changed = True
            elif tr_05 == "Brewer & Co. auctnrs":
                r["surname"] = f"{r.get('surname', '').strip()} Brewer & Co.".strip()
                r["trade"] = "Auctioneers"
                row_changed = True
            elif tr_05 == "Hancock & Co., Ltd.":
                r["surname"] = f"{r.get('surname', '').strip()} Hancock & Co., Ltd.".strip()
                r["trade"] = ""
                row_changed = True
            elif tr_05 == "Stanton& Parnall, solicitors":
                r["surname"] = f"{r.get('surname', '').strip()} Stanton & Parnall".strip()
                r["trade"] = "Solicitors"
                row_changed = True
            elif tr_05 == "Newport, Ltd., corn merchants & condiment Manufacturers":
                r["trade"] = "Corn Merchants & Condiment Manufacturers"
                row_changed = True
            elif tr_05 == "builder & McMullen, Miss House grcr":
                r["surname"] = "McMullen Alex & Miss McMullen"
                r["trade"] = "Builder & Grocer"
                row_changed = True
            elif tr_05 == "corn Dealers. S. Vincent, manager":
                r["surname"] = "Newcombe Bros. (S. Vincent, manager)"
                r["trade"] = "Corn Dealers"
                row_changed = True
            elif tr_05 == "Manchester" and "mantle manufactrs" in (r.get("surname") or "").lower():
                r["surname"] = "Burgess T. R. & Co."
                r["trade"] = "Mantle Manufacturers & Manchester Warehousemen"
                row_changed = True
            elif tr_05 == "Son, & Brown, civil engineers, architects surveyors, etc.":
                r["surname"] = "Kirby, Son & Brown"
                r["trade"] = "Civil Engineers, Architects & Surveyors"
                row_changed = True
            elif tr_05 == "J. Georgia" and (r.get("surname") or "").strip() == "Broadhouse":
                r["forename"] = "Thos. J."
                if not (r.get("building_name") or "").strip():
                    r["building_name"] = "Georgia"
                r["trade"] = ""
                row_changed = True
            elif tr_05 == "registrar births and deaths":
                r["trade"] = "Registrar of Births and Deaths"
                row_changed = True
            elif tr_05 == "M.O., S.P., A. & I.":
                r["trade"] = "Post Office"
                row_changed = True
            elif tr_05 == "malthouse Wilkinson Cottage R. maltster":
                r["surname"] = "Phillips & Sons (R. Wilkinson, maltster)"
                if not (r.get("building_name") or "").strip():
                    r["building_name"] = "Malthouse"
                r["trade"] = "Maltsters"
                row_changed = True
            elif tr_05 == "colliery proprietor Payne Thomas, foreman":
                r["surname"] = "T. G. Cartwright (Thomas Payne, foreman)"
                if not (r.get("building_name") or "").strip():
                    r["building_name"] = "Waterloo Wharf"
                r["trade"] = "Colliery Proprietor"
                row_changed = True
            elif tr_05 in {"Carpenter, Wenvoe", "clerk, Belmont", "solicitor, Dilston", "surgeon, Parkfield", "fitter, Heathfield", "clerk, Ermwood"}:
                t_part, h_part = [x.strip() for x in tr_05.split(",", 1)]
                if not (r.get("building_name") or "").strip():
                    r["building_name"] = h_part
                r["trade"] = t_part
                row_changed = True
            else:
                # Strip trailing ", etc." / ", etc" / ", &c." / ", &c" on multi-char trades
                m_etc = re.match(r"^([A-Za-z][A-Za-z\s&'\-\.,]{3,}?),\s*(?:etc|&c)\.?$", tr_05, re.I)
                if m_etc:
                    r["trade"] = m_etc.group(1).strip()
                    row_changed = True

        # Clean Victoria Place row-level anomalies (1848, 1895, 1904, 1927, 1936)
        if r.get("street") == "Victoria Place":
            yr_vp = (r.get("year") or "").strip()
            hn_vp = (r.get("house_number") or "").strip()
            bldg_vp = (r.get("building_name") or "").strip()
            sur_vp = (r.get("surname") or "").strip()
            fore_vp = (r.get("forename") or "").strip()
            tr_vp = (r.get("trade") or "").strip()
            if sur_vp == "Brewer" and fore_vp in {"E. W.", "E.W.", "R. E. W.", "R.E.W.", "REW"}:
                r["forename"] = "Reginald E. W."
                fore_vp = "Reginald E. W."
                row_changed = True
            if sur_vp == "Scott" and fore_vp in {"Mrs R. I.", "Mrs Richd I", "Mrs. R. I."}:
                r["forename"] = "Mrs. Richard I."
                fore_vp = "Mrs. Richard I."
                row_changed = True
            if sur_vp == "Moon" and fore_vp == "Miss":
                r["forename"] = "Miss M. K."
                fore_vp = "Miss M. K."
                row_changed = True
            if sur_vp == "Moon Misses" and not fore_vp:
                r["surname"], r["forename"] = "Moon", "Misses"
                sur_vp, fore_vp = "Moon", "Misses"
                row_changed = True
            if yr_vp == "1848":
                if hn_vp == "2" and "shipowner" in tr_vp.lower() and "&c" in tr_vp.lower():
                    r["trade"] = "Shipowner, Assurance Agent"
                    row_changed = True
                elif hn_vp == "7" and "young" in sur_vp.lower() and tr_vp.lower() == "and surgeon":
                    r["trade"] = "Surgeon"
                    row_changed = True
                elif hn_vp == "12" and sur_vp == "Renie":
                    r["surname"] = "Rennie"
                    row_changed = True
            elif yr_vp == "1865":
                if hn_vp == "8" and "howeand" in tr_vp.lower():
                    r["trade"] = "(firm of Howe and Corps)"
                    row_changed = True
                elif hn_vp == "9" and sur_vp.lower().startswith("esq., 9 victoria"):
                    dropped += 1
                    continue
            elif yr_vp == "1876":
                if hn_vp == "1" and sur_vp == "Scottage":
                    r["surname"], r["forename"], r["trade"] = "Scott", "Richard I.", "Surgeon"
                    row_changed = True
                elif hn_vp == "8" and tr_vp == "Elmis":
                    r["building_name"], r["trade"] = "Elms", ""
                    row_changed = True
                elif hn_vp == "12" and "ladies' school" in fore_vp.lower():
                    r["forename"], r["trade"] = "Mrs.", "Ladies' School"
                    row_changed = True
            elif yr_vp == "1878":
                if hn_vp == "6" and "wilkins" in sur_vp.lower():
                    r["forename"], r["surname"] = "Alfred", "Wilkins, A.C.P."
                    row_changed = True
            elif yr_vp == "1882":
                if not hn_vp and not sur_vp and not fore_vp and tr_vp.lower().startswith("from 88, stow hill"):
                    dropped += 1
                    continue
                elif hn_vp == "4-5" and bldg_vp == "John Baptist Mission House—the Sisters" and not sur_vp:
                    r["building_name"], r["surname"] = "", "John Baptist Mission House—the Sisters"
                    row_changed = True
                elif hn_vp == "6" and "wilkins" in sur_vp.lower():
                    r["forename"], r["surname"] = "Rev. Alfred", "Wilkins, A.C.P."
                    row_changed = True
            elif yr_vp == "1893":
                if bldg_vp.lower() == "ladiesschool" and sur_vp == "Hunter":
                    r["building_name"], r["trade"] = "", "Ladies' School"
                    row_changed = True
            elif yr_vp == "1894":
                if hn_vp == "13" and "wal-dron" in fore_vp.lower():
                    r["forename"] = re.sub(r"wal-dron", "Waldron", fore_vp, flags=re.I)
                    row_changed = True
            elif yr_vp == "1900":
                if hn_vp == "5" and sur_vp == "Kees" and fore_vp == "John":
                    r["surname"] = "Rees"
                    row_changed = True
                elif hn_vp == "12" and sur_vp == "Cross" and fore_vp == "J." and tr_vp.lower() == "trevor solicitor":
                    r["forename"], r["trade"] = "J. Trevor", "Solicitor"
                    row_changed = True
            elif yr_vp == "1905":
                if hn_vp == "4" and "poole" in sur_vp.lower() and not tr_vp:
                    r["trade"] = "Nurses"
                    row_changed = True
                elif hn_vp == "14" and sur_vp == "Gardner" and "architect" in fore_vp.lower():
                    r["forename"], r["trade"] = "William", "Architect"
                    row_changed = True
                elif hn_vp == "7" and sur_vp == "Brewer R. E. W. surgeon":
                    r["surname"], r["forename"], r["trade"] = "Brewer", "Reginald E. W.", "Surgeon"
                    row_changed = True
            elif yr_vp == "1906":
                if sur_vp == "Cooke" and fore_vp == "Thomas" and tr_vp == "Eborall":
                    r["forename"], r["trade"] = "Thomas Eborall", ""
                    row_changed = True
                elif hn_vp == "4" and "poole" in sur_vp.lower():
                    r["surname"], r["forename"], r["trade"] = "Poole & Thompson Mesdms", "", "Nurses"
                    row_changed = True
            elif yr_vp == "1908":
                if hn_vp == "8" and sur_vp == "Poole" and fore_vp == "& Thompson":
                    r["surname"], r["forename"], r["trade"] = "Poole & Thompson", "", "Nurses"
                    row_changed = True
            elif yr_vp == "1910":
                if bldg_vp == "Eborall" and sur_vp == "Cooke" and fore_vp == "Thomas":
                    r["building_name"], r["forename"] = "", "Thomas Eborall"
                    row_changed = True
                elif hn_vp == "8" and sur_vp == "Poole" and fore_vp == "& Thompson":
                    r["surname"], r["forename"], r["trade"] = "Poole & Thompson", "", "Nurses"
                    row_changed = True
            elif yr_vp == "1917":
                if hn_vp == "1" and sur_vp == "Mullens Cyril" and not fore_vp:
                    r["surname"], r["forename"] = "Mullens", "Cyril"
                    row_changed = True
                elif hn_vp == "7" and sur_vp == "Brewer R. E. W." and not fore_vp:
                    r["surname"], r["forename"] = "Brewer", "Reginald E. W."
                    row_changed = True
            elif yr_vp in {"1924", "1925"}:
                if hn_vp == "1" and sur_vp == "Morgan" and fore_vp == "Talisien":
                    r["surname"], r["forename"] = "Talisien", "Morgan"
                    row_changed = True
                elif yr_vp == "1925" and "mcgrath" in (sur_vp + " " + fore_vp).lower():
                    r["house_number"], r["building_name"], r["surname"], r["forename"] = "", "", "McGrath", "Owen"
                    row_changed = True
            elif yr_vp == "1903":
                if not sur_vp and fore_vp in {
                    "Lewis Henry",
                    "Frazer Alexander",
                    "Gabb Thomas",
                    "Gardner William",
                    "Thatcher Herbert E.",
                    "Bowen Sydney M.",
                }:
                    parts_vp = fore_vp.split(" ", 1)
                    r["surname"], r["forename"] = parts_vp[0], parts_vp[1]
                    row_changed = True
            elif yr_vp == "1895":
                if bldg_vp == "Hunter" and "ladies" in sur_vp.lower():
                    r["building_name"], r["surname"], r["forename"], r["trade"] = "", "Hunter", "Miss", "Ladies' School"
                    row_changed = True
                elif hn_vp == "13" and bldg_vp == "Ty Bryn" and "Wal-dron" in fore_vp:
                    r["surname"], r["forename"] = "Waldron", "Rev. Edgar"
                    row_changed = True
            elif yr_vp == "1904":
                if sur_vp == "Solva House Moon Miss MK,":
                    r["building_name"], r["surname"], r["forename"] = "Solva House", "Moon", "Miss M.K."
                    row_changed = True
                elif sur_vp == "Eborall Cooke Thos,":
                    r["surname"], r["forename"] = "Cooke", "Thomas Eborall"
                    row_changed = True
                elif sur_vp == "Garrett Miss,":
                    r["surname"], r["forename"] = "Garrett", "Miss"
                    row_changed = True
                elif sur_vp == "Brewer REW":
                    r["surname"], r["forename"] = "Brewer", "R. E. W."
                    row_changed = True
                elif sur_vp == "Hillstowe House Bezant E,":
                    r["building_name"], r["surname"], r["forename"] = "Hillstowe House", "Bezant", "E."
                    row_changed = True
                elif sur_vp == "Shotton JW,":
                    r["surname"], r["forename"] = "Shotton", "J. W."
                    row_changed = True
                elif sur_vp == "Bowen Sydney M,":
                    r["surname"], r["forename"] = "Bowen", "Sydney M."
                    row_changed = True
                elif fore_vp.endswith(","):
                    r["forename"] = fore_vp.rstrip(",")
                    row_changed = True
            elif yr_vp == "1927":
                if sur_vp == "Jenn ngs":
                    r["surname"] = "Jennings"
                    row_changed = True
                elif bldg_vp == "Jarman Albert" and not sur_vp:
                    r["building_name"], r["surname"], r["forename"] = "", "Jarman", "Albert"
                    row_changed = True
            elif yr_vp == "1936":
                if hn_vp == "1" and sur_vp == "Landers" and not tr_vp:
                    r["trade"] = "Sawyer"
                    row_changed = True
                elif hn_vp == "4" and sur_vp == "Thomas" and "d. h." in fore_vp.lower() and not tr_vp:
                    r["trade"] = "Crane Driver"
                    row_changed = True
                elif sur_vp == "Mathissen" and not tr_vp:
                    r["trade"] = "Ship Steward"
                    row_changed = True
                elif hn_vp == "10" and sur_vp == "Moore" and "walter" in fore_vp.lower() and not tr_vp:
                    r["trade"] = "Labourer"
                    row_changed = True
                elif sur_vp == "Stubbs" and fore_vp == "J." and not tr_vp:
                    r["trade"] = "Carpenter"
                    row_changed = True
                elif sur_vp == "Sidney" and not fore_vp and tr_vp == "Staton":
                    r["surname"], r["forename"], r["trade"] = "Staton", "Sidney", ""
                    row_changed = True
                elif sur_vp == "George" and not fore_vp and tr_vp == "Smith":
                    r["surname"], r["forename"], r["trade"] = "Smith", "George", ""
                    row_changed = True
                elif sur_vp == "Madame Flora" and not fore_vp and tr_vp == "Huxtable":
                    r["surname"], r["forename"], r["trade"] = "Huxtable", "Madame Flora", ""
                    row_changed = True
                elif hn_vp == "8" and not sur_vp and tr_vp == "James":
                    r["surname"], r["trade"] = "James", ""
                    row_changed = True
                elif hn_vp == "9" and sur_vp == "Miss G. H." and fore_vp == "Hillstowe house" and tr_vp == "Roberts":
                    r["building_name"], r["surname"], r["forename"], r["trade"] = "Hillstowe House", "Roberts", "Miss G. H.", ""
                    row_changed = True

        old = r.get("trade") or ""
        new = fix_trade(old)
        if new != old:
            r["trade"] = new
            row_changed = True

        # Strip trailing telephone numbers from trade (e.g. ". Nat. 221, Maindee", ". Tel. 3504", ". Nat. Tel. 878.")
        tr_tel = (r.get("trade") or "").strip()
        m_tel_num = re.search(r"[.;,]?\s*\b(?:Nat\.?\s*Tel\.?|Tel\.?|Nat\.?)\s*(?:No\.?\s*)?\d+.*$", tr_tel, re.I)
        if m_tel_num and m_tel_num.start() >= 4:
            left_tel = tr_tel[:m_tel_num.start()].strip().rstrip(".,;")
            if left_tel:
                r["trade"] = left_tel
                row_changed = True

        # Split merged two-line entries in trade (e.g. "labourer, 101 Evans Arthur, labourer")
        extra_row = None
        tr_ml = (r.get("trade") or "").strip()
        m_ml = re.match(
            r"^(.+?),\s*(\d{1,3}[A-Za-z]?)\s+([A-Z][A-Za-z'\-]+)\s+([A-Z][A-Za-z'\.\-]+),\s*([^,]+)$",
            tr_ml,
        )
        if not m_ml and (r.get("year") or "").strip() == "1886" and r.get("street") == "Marshes Road":
            m_ml = re.match(
                r"^(.+?),\s*(\d{1,3}[A-Za-z]?)\s+([A-Z][A-Za-z'\-]+)\s+([A-Z][A-Za-z'\.\-]+(?:\s+[A-Z]\.)?)\s+([a-z][A-Za-z\s]+)$",
                tr_ml,
            )
        if m_ml and not re.search(r"\b(?:street|road|st\.?|rd\.?|avenue|place|lane|hill|parade|terrace|crescent|square|dock|wharf|cardiff|london|bristol|villas?)\b", m_ml.group(4), re.I):
            t1, hn2, sur2, fore2, t2 = [x.strip() for x in m_ml.groups()]
            if t1.lower() == "rising sun" and not (r.get("building_name") or "").strip():
                r["building_name"] = "Rising Sun"
                r["trade"] = ""
            else:
                r["trade"] = fix_trade(t1)
            extra_row = dict(r)
            extra_row["house_number"] = hn2
            extra_row["building_name"] = ""
            extra_row["surname"] = sur2
            extra_row["forename"] = fore2
            extra_row["trade"] = fix_trade(t2)
            row_changed = True

        if row_changed:
            changed += 1
        kept_rows.append(r)
        if extra_row is not None:
            kept_rows.append(extra_row)

    # Resolve standalone "do" / "do." / "ditto" in trade from the preceding rows on the same (year, street)
    for i in range(1, len(kept_rows)):
        cur = kept_rows[i]
        cur_year = (cur.get("year") or "").strip()
        cur_street = (cur.get("street") or "").strip()
        cur_tr = (cur.get("trade") or "").strip()
        if not re.match(r"^(?:do\.?|ditto)$", cur_tr, re.I):
            continue
        cur_bldg = (cur.get("building_name") or "").strip()
        if re.search(r"\bSurgery\b", cur_bldg, re.I):
            cur["trade"] = "Surgery"
            changed += 1
            continue
        resolved = False
        for back in range(1, 4):
            if i - back < 0:
                break
            prev = kept_rows[i - back]
            if (prev.get("year") or "").strip() != cur_year or (prev.get("street") or "").strip() != cur_street:
                break
            prev_tr = (prev.get("trade") or "").strip()
            if (
                prev_tr
                and not re.match(r"^(?:do\.?|ditto|\(return\)|return|void|vacant)$", prev_tr, re.I)
                and not re.search(r"\bhere\s+(?:is|are)\b|,\s*do\.?$", prev_tr, re.I)
            ):
                cur["trade"] = prev_tr
                changed += 1
                resolved = True
                break
        if not resolved:
            prev = kept_rows[i - 1]
            if (prev.get("year") or "").strip() == cur_year and (prev.get("street") or "").strip() == cur_street:
                prev_bldg = (prev.get("building_name") or "").strip()
                if not (prev.get("trade") or "").strip() and prev_bldg and not cur_bldg:
                    cur["building_name"] = prev_bldg
                    cur["trade"] = ""
                    changed += 1

    # Collapse exact casing-variant groups to their dominant Title/Mixed-Case form
    case_counts: dict[str, Counter[str]] = defaultdict(Counter)
    for r in kept_rows:
        t_cur = (r.get("trade") or "").strip()
        if t_cur:
            case_counts[t_cur.lower()][t_cur] += 1
    case_canonical: dict[str, str] = {}
    for tl, cnts in case_counts.items():
        if len(cnts) > 1:
            # Prefer non-lowercase, non-ALL-CAPS (when len > 4) with highest count
            def _case_score(item):
                s, c = item
                is_title = not s.islower() and not (s.isupper() and len(s) > 4)
                return (1 if is_title else 0, 1 if s[0].isupper() else 0, c)
            case_canonical[tl] = max(cnts.items(), key=_case_score)[0]
    for r in kept_rows:
        t_cur = (r.get("trade") or "").strip()
        if t_cur:
            canon = case_canonical.get(t_cur.lower())
            if canon and canon != t_cur:
                r["trade"] = canon
                changed += 1

    # Fix 1903 Canal Street bleed (38 Canal Parade rows + 9 Canal Street rows + 41 Capel Crescent rows)
    cs_1903 = [
        r for r in kept_rows
        if (r.get("year") or "").strip() == "1903" and r.get("street") == "Canal Street"
    ]
    if (
        len(cs_1903) == 88
        and "central ironworks" in (cs_1903[0].get("building_name") or cs_1903[0].get("trade") or "").lower()
        and "kemp" in (cs_1903[38].get("surname") or "").lower()
        and "watts" in (cs_1903[47].get("surname") or "").lower()
        and "prance" in (cs_1903[87].get("surname") or "").lower()
    ):
        for r in cs_1903[:38]:
            r["street"] = "Canal Parade"
        for r in cs_1903[47:]:
            r["street"] = "Capel Crescent"
        changed += 79

    # Fix 1890 Havelock Street bleed (5 real Havelock St rows + 17 Henry Street Upper Part rows)
    hs_1890 = [
        r for r in kept_rows
        if (r.get("year") or "").strip() == "1890" and r.get("street") == "Havelock Street"
    ]
    if (
        len(hs_1890) == 22
        and "lowe" in (hs_1890[0].get("surname") or "").lower()
        and "presbyterian" in (hs_1890[4].get("forename") or hs_1890[4].get("building_name") or "").lower()
        and "griffiths" in (hs_1890[6].get("surname") or "").lower()
    ):
        for r in hs_1890[5:]:
            r["street"] = "Henry Street"
            if (r.get("forename") or "").strip().lower() in {"do.", "do"}:
                r["forename"] = "Building"
        changed += 17

    # Fix 1913 Devon Place bleed (rows 75..131 are Dewstow Street Nos. 55..85 & 74..2)
    dp_1913 = [
        r for r in kept_rows
        if (r.get("year") or "").strip() == "1913" and r.get("street") == "Devon Place"
    ]
    if (
        len(dp_1913) == 132
        and (dp_1913[74].get("house_number") or "").strip() == "1A"
        and "partridge" in (dp_1913[74].get("surname") or "").lower()
        and (dp_1913[75].get("house_number") or "").strip() == "55"
        and "timmins" in (dp_1913[75].get("surname") or "").lower()
    ):
        for r in dp_1913[75:]:
            r["street"] = "Dewstow Street"
        changed += len(dp_1913[75:])

    # Fix 1895 Victoria Place bleed (rows 6..32 are Victoria Crescent Nos. 5..30)
    vp_1895 = [
        r for r in kept_rows
        if (r.get("year") or "").strip() == "1895" and r.get("street") == "Victoria Place"
    ]
    if (
        len(vp_1895) == 48
        and (vp_1895[6].get("house_number") or "").strip() == "5"
        and "winmill" in (vp_1895[6].get("surname") or "").lower()
        and (vp_1895[32].get("house_number") or "").strip() == "30"
        and "jackson" in (vp_1895[32].get("surname") or "").lower()
    ):
        for r in vp_1895[6:33]:
            r["street"] = "Victoria Crescent"
        changed += 27

    # Fix 1902 Victoria Place bleed (rows 0..43 are Vivian Road Nos. 25..57 & 54..2; rows 44..46 are Victoria Lane Nos. 2..4)
    vp_1902 = [
        r for r in kept_rows
        if (r.get("year") or "").strip() == "1902" and r.get("street") == "Victoria Place"
    ]
    if (
        len(vp_1902) == 62
        and (vp_1902[0].get("house_number") or "").strip() == "25"
        and "edwards" in (vp_1902[0].get("surname") or "").lower()
        and (vp_1902[44].get("house_number") or "").strip() == "2"
        and "price" in (vp_1902[44].get("surname") or "").lower()
    ):
        for r in vp_1902[:44]:
            r["street"] = "Vivian Road"
        for r in vp_1902[44:47]:
            r["street"] = "Victoria Lane"
        changed += 47

    # Fix 1906 Victoria Place bleed (rows 16..32 are Victoria Crescent Nos. 18..30 & 11..14)
    vp_1906 = [
        r for r in kept_rows
        if (r.get("year") or "").strip() == "1906" and r.get("street") == "Victoria Place"
    ]
    if (
        len(vp_1906) == 33
        and (vp_1906[16].get("house_number") or "").strip() == "18"
        and "ravenscroft" in (vp_1906[16].get("surname") or "").lower()
        and (vp_1906[28].get("house_number") or "").strip() == "30"
        and "deacon" in (vp_1906[28].get("surname") or "").lower()
    ):
        for r in vp_1906[16:]:
            r["street"] = "Victoria Crescent"
        changed += 17

    # Fix 1890, 1895 (rows 0..5), and 1904 (rows 13..16) Victoria Place bleeds
    vp_1890 = [
        r for r in kept_rows
        if (r.get("year") or "").strip() == "1890" and r.get("street") == "Victoria Place"
    ]
    if (
        len(vp_1890) == 20
        and (vp_1890[0].get("house_number") or "").strip() == "1"
        and "howell" in (vp_1890[0].get("surname") or "").lower()
        and (vp_1890[4].get("house_number") or "").strip() == "1"
        and "scott" in (vp_1890[4].get("surname") or "").lower()
    ):
        for r in vp_1890[:4]:
            r["street"] = "Victoria Lane"
        changed += 4

    vp_1895_top = [
        r for r in kept_rows
        if (r.get("year") or "").strip() == "1895" and r.get("street") == "Victoria Place"
    ]
    if (
        len(vp_1895_top) == 21
        and (vp_1895_top[0].get("house_number") or "").strip() == "15"
        and "morgan" in (vp_1895_top[0].get("surname") or "").lower()
        and (vp_1895_top[6].get("house_number") or "").strip() == "1"
        and "scott" in (vp_1895_top[6].get("surname") or "").lower()
    ):
        for r in vp_1895_top[:6]:
            r["street"] = "Victoria Road"
        changed += 6

    vp_1904 = [
        r for r in kept_rows
        if (r.get("year") or "").strip() == "1904" and r.get("street") == "Victoria Place"
    ]
    if (
        len(vp_1904) == 17
        and (vp_1904[13].get("house_number") or "").strip() == "15"
        and "martin" in (vp_1904[13].get("surname") or "").lower()
        and (vp_1904[16].get("house_number") or "").strip() == "18"
    ):
        for r in vp_1904[13:]:
            r["street"] = "Victoria Road"
        changed += 4

    # Fix 1914 Victoria Road bleed (all 100 rows Nos. 31..128 + Congregational Church belong to Victoria Avenue)
    vr_1914 = [
        r for r in kept_rows
        if (r.get("year") or "").strip() == "1914" and r.get("street") == "Victoria Road"
    ]
    if (
        len(vr_1914) == 100
        and (vr_1914[0].get("house_number") or "").strip() == "31"
        and "hylands" in (vr_1914[0].get("surname") or "").lower()
        and (vr_1914[98].get("house_number") or "").strip() == "128"
    ):
        for r in vr_1914:
            r["street"] = "Victoria Avenue"
        changed += len(vr_1914)

    # Fix 1910 Havelock Street bleed (rows 5..106 are Henry Street Nos. 5..106)
    hs_1910 = [
        r for r in kept_rows
        if (r.get("year") or "").strip() == "1910" and r.get("street") == "Havelock Street"
    ]
    if (
        len(hs_1910) == 107
        and "presbyterian" in (hs_1910[4].get("surname") or hs_1910[4].get("building_name") or "").lower()
        and (hs_1910[5].get("house_number") or "").strip() == "5"
        and "quick" in (hs_1910[5].get("surname") or "").lower()
    ):
        for r in hs_1910[5:]:
            r["street"] = "Henry Street"
        changed += len(hs_1910[5:])

    # Fix 1908 Victoria Road bleed (all 31 rows Nos. 57..2 + Alsop & Hayes belong to Vivian Road)
    vr_1908 = [
        r for r in kept_rows
        if (r.get("year") or "").strip() == "1908" and r.get("street") == "Victoria Road"
    ]
    if (
        len(vr_1908) == 31
        and (vr_1908[0].get("house_number") or "").strip() == "57"
        and "tovey" in (vr_1908[0].get("surname") or "").lower()
        and (vr_1908[29].get("house_number") or "").strip() == "2"
    ):
        for r in vr_1908:
            r["street"] = "Vivian Road"
        changed += len(vr_1908)

    # Fix 1893 Duke Street bleed (rows 4..98 Nos. 51..144 belong to Duckpool Road)
    ds_1893 = [
        r for r in kept_rows
        if (r.get("year") or "").strip() == "1893" and r.get("street") == "Duke Street"
    ]
    if (
        len(ds_1893) == 99
        and (ds_1893[4].get("house_number") or "").strip() == "51"
        and "powis" in (ds_1893[4].get("surname") or "").lower()
        and (ds_1893[98].get("house_number") or "").strip() == "144"
    ):
        for r in ds_1893[4:]:
            r["street"] = "Duckpool Road"
        changed += len(ds_1893[4:])

    # Fix 1899 Powell's Place bleed (rows 6..52 Nos. 55..75 & 54..2 belong to Power Street)
    pp_1899 = [
        r for r in kept_rows
        if (r.get("year") or "").strip() == "1899" and r.get("street") == "Powell's Place"
    ]
    if (
        len(pp_1899) == 53
        and (pp_1899[6].get("house_number") or "").strip() == "55"
        and "massey" in (pp_1899[6].get("surname") or "").lower()
        and (pp_1899[52].get("house_number") or "").strip() == "2"
    ):
        for r in pp_1899[6:]:
            r["street"] = "Power Street"
        changed += len(pp_1899[6:])

    # Fix 1900 Powell's Place bleed (rows 1..24 Nos. 60..4 belong to Power Street)
    pp_1900 = [
        r for r in kept_rows
        if (r.get("year") or "").strip() == "1900" and r.get("street") == "Powell's Place"
    ]
    if (
        len(pp_1900) == 25
        and (pp_1900[1].get("house_number") or "").strip() == "60"
        and "desmond" in (pp_1900[1].get("surname") or "").lower()
        and (pp_1900[24].get("house_number") or "").strip() == "4"
    ):
        for r in pp_1900[1:]:
            r["street"] = "Power Street"
        changed += len(pp_1900[1:])

    # Fix 1927 Penylan Terrace bleed (rows 21..38 Nos. 116..88 + Lock-Up Shops belong to Penylan Road)
    pt_1927 = [
        r for r in kept_rows
        if (r.get("year") or "").strip() == "1927" and r.get("street") == "Penylan Terrace"
    ]
    if (
        len(pt_1927) == 39
        and (pt_1927[21].get("house_number") or "").strip() == "116"
        and "pater" in (pt_1927[21].get("surname") or "").lower()
        and (pt_1927[38].get("house_number") or "").strip() == "88"
    ):
        for r in pt_1927[21:]:
            r["street"] = "Penylan Road"
        changed += len(pt_1927[21:])

    if changed or dropped:
        with open(path, "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=fieldnames)
            w.writeheader()
            w.writerows(kept_rows)
    return changed + dropped


def main() -> None:
    known_surnames = build_known_surnames(DATA_CSV)
    street_name_pairs = build_street_name_pairs(DATA_CSV)
    known_buildings = build_known_buildings(DATA_CSV, known_surnames)
    total = process_csv(DATA_CSV, known_surnames, street_name_pairs, known_buildings)
    print(f"Updated {total} rows in {DATA_CSV.name}.")

    for vol_csv in sorted(VOL_DIR.glob("*_cleaned.csv")):
        vc = process_csv(vol_csv, known_surnames, street_name_pairs, known_buildings)
        if vc:
            print(f"Updated {vc} rows in {vol_csv.name}.")


if __name__ == "__main__":
    main()
