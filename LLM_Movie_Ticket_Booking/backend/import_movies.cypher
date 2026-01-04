// Run this in Neo4j Browser or via the Neo4j Aura import UI after uploading IMDB-Movie-Data.csv
// Adjust file name/path as needed
LOAD CSV WITH HEADERS FROM 'file:///IMDB-Movie-Data.csv' AS row
MERGE (m:Movie {ids: row.Ids})
SET m.title = row.Title,
    m.description = row.Description,
    m.year = toInteger(row.Year),
    m.runtime = CASE WHEN row.`Runtime (Minutes)` <> '' THEN toInteger(row.`Runtime (Minutes)`) ELSE NULL END,
    m.rating = CASE WHEN row.Rating <> '' THEN toFloat(row.Rating) ELSE NULL END,
    m.votes = CASE WHEN row.Votes <> '' THEN toInteger(row.Votes) ELSE NULL END,
    m.revenue = CASE WHEN row.`Revenue (Millions)` <> '' THEN toFloat(row.`Revenue (Millions)`) ELSE NULL END;

// Genres (comma-separated)
WITH row, m
UNWIND split(row.Genre, ',') AS g
WITH m, trim(g) AS gtype WHERE gtype <> ''
MERGE (gen:Genre {type: gtype})
MERGE (m)-[:IN]->(gen);

// Directors (comma-separated)
WITH row, m
UNWIND split(row.Director, ',') AS d
WITH m, trim(d) AS dname WHERE dname <> ''
MERGE (dir:Director {name: dname})
MERGE (dir)-[:DIRECTED]->(m);

// Actors (comma-separated)
WITH row, m
UNWIND split(row.Actors, ',') AS a
WITH m, trim(a) AS aname WHERE aname <> ''
MERGE (act:Actor {name: aname})
MERGE (act)-[:ACTED_IN]->(m);
