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