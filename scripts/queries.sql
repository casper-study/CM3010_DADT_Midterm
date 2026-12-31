-- Brand Common Defect
SELECT defect, make.name, COUNT(defect) AS defect_count FROM recall
LEFT JOIN make ON recall.make_id = make.id
GROUP BY defect, make.name
ORDER BY defect_count DESC LIMIT 10;

-- Distribution of vehicle type being recalled
SELECT type.code, COUNT(recall.recall_number) AS type_count FROM type
LEFT JOIN recall ON type.code = recall.type
GROUP BY type.code
ORDER BY type_count DESC;

-- Largest affect number of vehicle models
SELECT RB.recall_number, COUNT(DISTINCT RB.model_id) as counts, M.name AS make_name
FROM recall_batch AS RB
LEFT JOIN recall AS R
ON RB.recall_number = R.recall_number
LEFT JOIN make AS M
ON R.make_id = M.id
GROUP BY RB.recall_number, M.name
ORDER BY counts DESC LIMIT 10;

-- Largest number of recalls
SELECT RB.recall_number, M.name,
CASE
    WHEN COUNT(DISTINCT vehicle_number) = 1 THEN MAX(vehicle_number)
    ELSE SUM(vehicle_number)
END AS estimated_vehicles
FROM recall_batch AS RB
LEFT JOIN recall AS R
ON RB.recall_number = R.recall_number
LEFT JOIN make AS M
ON R.make_id = M.id
GROUP BY RB.recall_number, M.name
ORDER BY estimated_vehicles DESC LIMIT 10;

-- Second hand vehicle recall history
-- In this show cases, I assumed I am searching a Ford Fiesta from 2018
SELECT 
    RB.recall_number,
    M.name,
    R.concern,
    R.defect,
    R.remedy,
    MO.name AS model_name
FROM recall_batch AS RB
LEFT JOIN recall AS R
ON RB.recall_number = R.recall_number
LEFT JOIN make as M
ON R.make_id = M.id
LEFT JOIN model as MO
ON RB.model_id = MO.id
WHERE (
    M.name LIKE '%FORD%'
    AND MO.name LIKE '%FIESTA%'
    AND (RB.build_start IS NULL OR RB.build_start <= '2018-12-31')
    AND (RB.build_end IS NULL OR RB.build_end >= '2018-01-01')
);






