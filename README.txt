psql -h ordb-postgres.cyxko4m020ze.us-east-1.rds.amazonaws.com -p 5432 -U vote -d ordb
pass: Vote@2025

psql -h ordb-postgres.cyxko4m020ze.us-east-1.rds.amazonaws.com -p 5432 -U marisa -d ordb
pass: Marisa123


New York State election results viewer by election district, with precinct-level maps for 2020–2025. Includes a Python data pipeline that processes shapefiles and election CSVs into GeoJSON/JSON for a Leaflet-based interactive web map, covering Assembly, State Senate, and Congressional districts.

Or a shorter one-liner for the GitHub "About" field (160 char limit):

Interactive precinct-level election results map for New York State (2020–2025), built with Leaflet and a Python shapefile-to-GeoJSON pipeline.

ordb=> \d geography.counties
                     Table "geography.counties"
  Column   |         Type          | Collation | Nullable | Default
-----------+-----------------------+-----------+----------+---------
 county    | character(3)          |           |          |
 cnty_name | character varying(12) |           |          |
Indexes:
    "counties_key" btree (county)


drop view electiondata;
create view electiondata as select yr,party,race,c.county,c.cnty_name,cm.mcd,cm.ward,cm.ed,total,dem,rep,con,rtl,lib,ind,(coalesce(fre,0)+coalesce(wf,0)+coalesce(gre,0)+coalesce(wep,0)+coalesce(scc,0)+coalesce(ref,0)+coalesce(lbt,0)+coalesce(sam,0)+coalesce(oth,0)) oth,blank from vote.cmvotes cm,geography.counties c where yr in('20','21','22','23','24','25','26') and cm.county=c.county and party='G' and race<>9 and race <> 10 and race < 71;

\copy (select * from electiondata) TO 'X:/Marisa/ElectionDataApp/elecdata20-26.csv'  WITH (FORMAT CSV, HEADER);

drop view electiondata_cnty;
create view electiondata_cnty as select yr,party,race,c.county,c.cnty_name,sum(total) total,sum(dem) dem,sum(rep) rep,sum(con) con,sum(rtl) rtl,sum(lib) lib,sum(ind) ind,sum((coalesce(fre,0)+coalesce(wf,0)+coalesce(gre,0)+coalesce(wep,0)+coalesce(scc,0)+coalesce(ref,0)+coalesce(lbt,0)+coalesce(sam,0)+coalesce(oth,0))) oth,sum(blank) blank from vote.cmvotes cm,geography.counties c where yr in('20','21','22','23','24','25','26') and cm.county=c.county and party='G' and race<>9 and race <> 10 and race < 71 group by yr,party,race,c.county,c.cnty_name;

\copy (select * from electiondata_cnty) TO 'X:/Marisa/ElectionDataApp/electiondata_cnty20-26.csv'  WITH (FORMAT CSV, HEADER);



Provide Kiro with:
-------------------
elecdata20-26.csv
Race_codes.csv

And the following prompt:
--------------------------
The file:elecdata20-25.csv includes data for different: years (yr),races (race or racename, same thing),all the counties in NY state at the election district level of geography (county,mcd,ward,ed). The data for each year correspond to the shapefile with the name: ed(yr). I want to create an application that allows the user to choose:
1rst the election year (yr)
2nd the race they are interested in (racename should be the choice)
3rd the field they want the election district map to be shaded on (the election ditrict map is ed(yr) shapefile and the fields are:total,dem,rep,con,rtl,lib,ind,oth, and blank. when hovering over an election ditrict, the field shaded on should be displayed on the legend. I'd like the ny election districts displayed over a free ny state map like the one prom the X:\ProfilesAll application.

cd X:\Marisa\ElectionDataApp
powershell -ExecutionPolicy Bypass -File start-server.ps1 -Port 8000

http://localhost:8000/ 


In GITHUB
user name: marisavallve
passward:?

--------------------------------------------
The Election Data application I was working on is now running in our server. It allows exploring New York State election results at the Election District (ED) level, with interactive precinct-level maps covering elections from 2020 through 2025. The platform includes results for every election held within each year and supports geographic analysis across New York State Assembly, State Senate, and U.S. Congressional districts.

The application is powered by a Python-based data pipeline that ingests and processes election result CSV files and geographic shapefiles, transforming them into optimized datasets for a Leaflet.js interactive mapping interface. Users can visualize election outcomes, compare voting patterns across precincts, and explore district-level results through an intuitive web map.

Key Features

Election District (ED) level election results for New York State
Precinct-level interactive maps for elections from 2020–2025
Coverage of all elections within each year
Support for Assembly, State Senate, and Congressional districts
Python ETL pipeline for processing shapefiles and election datasets
Leaflet-based web mapping interface for fast, interactive visualization
Geographic exploration and analysis of voting patterns across districts and precincts

This application serves as a comprehensive election analysis and mapping platform for researchers, policymakers, campaigns, journalists, and the public.

-------------------------------------------------------------------------
to add enrollment and turnout
-----------------------------
drop view electiondata;
create view electiondata as select yr,party,race,c.county,c.cnty_name,cm.mcd,cm.ward,cm.ed,total,dem,rep,con,rtl,lib,(coalesce(ind,0)+coalesce(fre,0)+coalesce(wf,0)+coalesce(gre,0)+coalesce(wep,0)+coalesce(scc,0)+coalesce(ref,0)+coalesce(lbt,0)+coalesce(sam,0)+coalesce(oth,0)) oth,blank from vote.cmvotes cm,geography.counties c where yr in('20','21','22','23','24','25','26') and cm.county=c.county and (party='G' or party='E') and race<>9 and race < 71;

select yr,party, race, count(*) as row_count
from electiondata
group by yr,party, race
order by yr,race, party;

drop view electiondata_cnty;
create view electiondata_cnty as select yr,party,race,c.county,c.cnty_name,sum(total) total,sum(dem) dem,sum(rep) rep,sum(con) con,sum(rtl) rtl,sum(lib) lib,sum((coalesce(ind,0)+coalesce(fre,0)+coalesce(wf,0)+coalesce(gre,0)+coalesce(wep,0)+coalesce(scc,0)+coalesce(ref,0)+coalesce(lbt,0)+coalesce(sam,0)+coalesce(oth,0))) oth,sum(blank) blank from vote.cmvotes cm,geography.counties c where  yr in('20','21','22','23','24','25','26') and cm.county=c.county and (party='G' or party='E') and race<>9 and race < 71 group by yr,party,race,c.county,c.cnty_name;

\copy (select * from electiondata_cnty) TO 'X:/Marisa/ElectionDataApp/electiondata_cnty20-26.csv'  WITH (FORMAT CSV, HEADER);
-----------------------------------------------------------------------------------------------
turnout:
-------
drop view enrolm;
create view enrolm as select  yr,party,race,c.county,c.cnty_name,cm.mcd,cm.ward,cm.ed,total,dem,rep,con,rtl,(coalesce(ind,0)+coalesce(fre,0)+coalesce(wf,0)+coalesce(gre,0)+coalesce(wep,0)+coalesce(scc,0)+coalesce(ref,0)+coalesce(lbt,0)+coalesce(sam,0)+coalesce(oth,0)) oth,blank from vote.cmvotes cm,geography.counties c where yr in('20','21','22','23','24','25','26') and cm.county=c.county and party='E' and race=10 and race < 71;

drop view enrolm_cnty;
create view enrolm_cnty as select  yr,party,race,c.county,c.cnty_name,sum(total) total,sum(dem) dem,sum(rep) rep,sum(con) con,sum(rtl) rtl,
sum((coalesce(ind,0)+coalesce(fre,0)+coalesce(wf,0)+coalesce(gre,0)+coalesce(wep,0)+coalesce(scc,0)+coalesce(ref,0)+coalesce(lbt,0)+coalesce(sam,0)+coalesce(oth,0))) oth,sum(blank) blank from vote.cmvotes cm,geography.counties c where yr in('20','21','22','23','24','25','26') and cm.county=c.county and party='E' and race=10 and race < 71 group by yr,party,race,c.county,c.cnty_name;

I need to create a new "race"=99 for tunout. I will divide all the elections (except E) by the turnout table to create a turnout table:

drop view turnout;

create view turnout as
select el.yr, el.race, el.county, el.cnty_name, el.mcd, el.ward, el.ed,
       el.total::numeric / nullif(en.total, 0) as total_turnout
from electiondata el
join enrolm en
  on  el.yr = en.yr
  and el.county = en.county
  and el.cnty_name = en.cnty_name
  and el.mcd = en.mcd
  and el.ward = en.ward
  and el.ed = en.ed
where el.party = 'G';

\copy (select * from turnout) TO 'X:/Marisa/ElectionDataApp/turnout.csv'  WITH (FORMAT CSV, HEADER);

create view turnout_cnty as
select el.yr,
       'T'::char(1) as party,
       99           as race,
       el.county, el.cnty_name,
       round(100.0 * el.total / nullif(en.total, 0))::int as total,
       null::int as dem, null::int as rep, null::int as con,
       null::int as rtl, null::int as lib, null::int as oth, null::int as blank
from electiondata_cnty el
join electiondata_cnty en
  on  en.party = 'E' and en.race = 10
  and en.yr = el.yr and en.county = el.county
where el.party = 'G' and el.race <> 10;

\copy (select * from turnout_cnty) TO 'X:/Marisa/ElectionDataApp/turnout.csv'  WITH (FORMAT CSV, HEADER);

open X:\Marisa\ElectionDataApp\.agents\tasks\turnout-notes.md


select yr,party, race, count(*) as row_count
from turnout
group by yr,party, race
order by yr,race, party;

\copy (select * from electiondata) TO 'X:/Marisa/ElectionDataApp/elecdata20-26.csv'  WITH (FORMAT CSV, HEADER);

drop view electiondata_cnty;
create view electiondata_cnty as select yr,party,race,c.county,c.cnty_name,sum(total) total,sum(dem) dem,sum(rep) rep,sum(con) con,sum(rtl) rtl,sum(lib) lib,sum(ind) ind,sum((coalesce(fre,0)+coalesce(wf,0)+coalesce(gre,0)+coalesce(wep,0)+coalesce(scc,0)+coalesce(ref,0)+coalesce(lbt,0)+coalesce(sam,0)+coalesce(oth,0))) oth,sum(blank) blank from vote.cmvotes cm,geography.counties c where yr in('20','21','22','23','24','25','26') and cm.county=c.county and party='G' and race<>9 and race <> 10 and race < 71 group by yr,party,race,c.county,c.cnty_name;

\copy (select * from electiondata_cnty) TO 'X:/Marisa/ElectionDataApp/electiondata_cnty20-26.csv'  WITH (FORMAT CSV, HEADER);
