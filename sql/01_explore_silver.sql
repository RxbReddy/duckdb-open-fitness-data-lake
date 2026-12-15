SELECT
    COUNT(*) AS total_observations,
    COUNT(DISTINCT subject_id) AS total_participants,
    COUNT(DISTINCT activity_id) AS total_activities
FROM silver_observations;


SELECT
    dataset_split,
    activity_name,
    COUNT(*) AS observation_count
FROM silver_observations
GROUP BY dataset_split, activity_name
ORDER BY dataset_split, observation_count DESC;


SELECT
    subject_id,
    COUNT(*) AS total_observations,
    COUNT(DISTINCT activity_name) AS activities_performed
FROM silver_observations
GROUP BY subject_id
ORDER BY total_observations DESC;


SELECT
    activity_name,
    ROUND(AVG("tBodyAcc-mean()-X"), 4) AS avg_body_acc_x,
    ROUND(AVG("tBodyAcc-mean()-Y"), 4) AS avg_body_acc_y,
    ROUND(AVG("tBodyAcc-mean()-Z"), 4) AS avg_body_acc_z
FROM silver_observations
GROUP BY activity_name
ORDER BY activity_name;


