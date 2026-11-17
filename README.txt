psql -h ordb-postgres.cyxko4m020ze.us-east-1.rds.amazonaws.com -p 5432 -U vote -d ordb
pass: Vote@2025

psql -h ordb-postgres.cyxko4m020ze.us-east-1.rds.amazonaws.com -p 5432 -U marisa -d ordb
pass: Marisa123


ordb=> \d geography.counties
                     Table "geography.counties"
  Column   |         Type          | Collation | Nullable | Default
-----------+-----------------------+-----------+----------+---------
 county    | character(3)          |           |          |
 cnty_name | character varying(12) |           |          |
Indexes:
    "counties_key" btree (county)


drop view electiondata;
create view electiondata as select yr,party,race,c.county,c.cnty_name,cm.mcd,cm.ward,cm.ed,total,dem,rep,con,rtl,lib,ind,(coalesce(fre,0)+coalesce(wf,0)+coalesce(gre,0)+coalesce(wep,0)+coalesce(scc,0)+coalesce(ref,0)+coalesce(lbt,0)+coalesce(sam,0)+coalesce(oth,0)) oth,blank from vote.cmvotes cm,geography.counties c where yr in('20','21','22','23','24','25') and cm.county=c.county and party='G';

\copy (select * from electiondata) TO 'X:/Marisa/ElectionDataApp/elecdata20-25.csv'  WITH (FORMAT CSV, HEADER);

something is wrong with mayor 2025
---------------------------------
create view mayor25 as select county,mcd,ward,ed,total,dem,rep,con,rtl,lib,ind,coalesce(fre,0) fre,coalesce(wf,0) wf,coalesce(gre,0) gre,coalesce(wep,0) wep,coalesce(scc,0) scc,coalesce(ref,0) ref,coalesce(lbt,0) lbt,coalesce(sam,0) sam,coalesce(oth,0) oth,blank from vote.cmvotes where yr='25' and party='G' and race=20;

Provide Kiro with:
-------------------
elecdata20-25.csv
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
