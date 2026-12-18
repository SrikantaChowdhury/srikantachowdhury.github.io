# Sri Chowdhury

Edit the .yml files in a local checkout. These use JSON syntax, a subset of YAML. Keep double quotes and commas between entries. Run `python3 build.py` here, open index.html to check, then commit the edited data and generated HTML together and push to main. GitHub Pages serves the root directory.

- Home, Research and Contact use site.yml. Separate paragraphs of the biography and research summary with `\n\n`.
- Research uses overview and the studies list in each theme. Each study has a heading, body, and optional papers as pairs of link text and DOI. Separate paragraphs with a blank line encoded as `\n\n`. A publication pair links to a year on the Publications page.
- Add a paper by duplicating a publications.yml object. Set year, citation, bare DOI and selected (true for the home page). Use * for equal authorship. Years sort automatically.
- Add a news.yml entry in reverse chronological order, using date and text. Dates may be “2026”, “Jan 2026” or “Jan 7, 2026”. Home and News display a single year heading per group and preserve the order within each year. Use label and url to link an exact phrase within text. The first three entries also appear on Home. Edit awards.yml in display order.
- The homepage links to the full CV download. The existing cv.html address remains available for bookmarks, with links to view and download the PDF and text highlights from site.yml and awards.yml. Replace Chowdhury-CV.pdf with the approved file, then update the PDF version and page count in build.py. Rebuild and commit the PDF and site changes together.
- Navigation and the shared copyright footer are defined in build.py. The footer uses home_name and the year of the build.
- For a lab, change title and set lab to true in site.yml. Fill join and add member descriptions as strings in people.yml. Rebuild and commit the new pages. The bio moves to People under Principal investigator. With lab false, neither page is built.
- For a custom domain, configure DNS and the Pages domain and add CNAME at the root. Links are relative.

## Contact and link behavior

Contact uses the department, institution, street and city from site.yml. Only the street and city go into the Google Maps URL. The locally hosted campus.svg is a schematic based on [Columbia’s campus map](https://publicsafety.columbia.edu/sites/publicsafety.columbia.edu/files/content/cuimccampusmap.pdf). Update the diagram and map_alt if the location changes. The interactive university map uses campus_map.

The link helper gives web links and the three research shortcuts a visible ↗ and a screen reader announcement. These links open in a new tab. Use → for ordinary same-tab navigation and ↓ for downloads.
