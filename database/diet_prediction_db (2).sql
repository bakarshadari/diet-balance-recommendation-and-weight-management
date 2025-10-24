-- phpMyAdmin SQL Dump
-- version 5.2.1
-- https://www.phpmyadmin.net/
--
-- Host: 127.0.0.1
-- Generation Time: Jul 27, 2025 at 02:32 PM
-- Server version: 10.4.32-MariaDB
-- PHP Version: 8.0.30

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Database: `diet_prediction_db`
--

-- --------------------------------------------------------

--
-- Table structure for table `admins`
--

CREATE TABLE `admins` (
  `id` int(11) NOT NULL,
  `username` varchar(50) NOT NULL,
  `password_hash` varchar(255) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci;

--
-- Dumping data for table `admins`
--

INSERT INTO `admins` (`id`, `username`, `password_hash`) VALUES
(1, 'admin', 'scrypt:32768:8:1$MSrF0nO9RjGFs6FN$6a1fb390d730ca6a4b7a70c604944dad6082cf714c5a0d3785ad864b3e7069a9d1cb74cd16e0e4496df3604475186b57802b98a04bcf890f7f7fcf1b859377f8');

-- --------------------------------------------------------

--
-- Table structure for table `coaches`
--

CREATE TABLE `coaches` (
  `id` int(11) NOT NULL,
  `username` varchar(255) NOT NULL,
  `password_hash` varchar(255) NOT NULL,
  `name` varchar(255) NOT NULL,
  `specialty` varchar(255) DEFAULT NULL,
  `contact_info` varchar(255) DEFAULT NULL,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci;

--
-- Dumping data for table `coaches`
--

INSERT INTO `coaches` (`id`, `username`, `password_hash`, `name`, `specialty`, `contact_info`, `created_at`) VALUES
(1, 'coach1', 'scrypt:32768:8:1$BHYt3AFTJu5L5ShS$b78158e9aad39558f4ea3f995a9fcaea3b8afc1ef9eedd3c47e43d1d89be143b2781b203129a6535defed86a56227adfb03316d3d55c1cf2a445bf36522f7b73', 'Dr. Amina Mohamed', 'Clinical Dietitian', 'amina.m@example.com', '2025-07-26 11:15:30'),
(2, 'Abdishakuur', 'scrypt:32768:8:1$y8DIaHkxLcIswYX3$335c114026c8bf02d8e6323b614cb022a537c0aab2ac504cb8d08fdf3e608680a4b1e56f895e3f7b32e151f03fcd9b024ab27ded2a88d3eb73148b28c2e48a24', 'Abdishakuur', 'neutrinos', 'Abdishakuur@gmail.com', '2025-07-26 12:03:52'),
(3, 'siyaad', 'scrypt:32768:8:1$2nzslAvG0DkE91t2$761b25a4fedf013dcd72718a19b78b384a41be07df50169f0be27d29234cc9156ff8a3313aabc3781a5b0744d56225e87c88e433183e352d316868b6a8b82188', 'siyaad Abukar', 'expert for balanced diet', 'siyaad@gmail.com', '2025-07-26 14:16:36'),
(4, 'kafi', 'scrypt:32768:8:1$kll860EfsYSmjTvV$f51f90862aaf16b4c3cd19a55e7b32d4150fe5b8a41dd147ad471c4db241ede5c385c86db763464a129902f333a6a7bbcf61c50aba8340b6417be75d6eb36678', 'kafi cali', 'nerologist', 'kafi@gmail.com', '2025-07-26 14:28:12'),
(5, 'jaylaani', 'scrypt:32768:8:1$exjT9ZuLvuozupG1$4a78e95219d1b9060589e7c9aa2ab77c8ddb6419f7a11e6f556ebb3058ecec0462da742a15483b272bf363de0a2e0f959fe785bca207ea29050b04056bd52227', 'jaylaani', 'feeds expert', 'jaylaani@gmail.com', '2025-07-27 12:24:39');

-- --------------------------------------------------------

--
-- Table structure for table `coach_recommendations`
--

CREATE TABLE `coach_recommendations` (
  `id` int(11) NOT NULL,
  `user_id` int(11) NOT NULL,
  `coach_id` int(11) NOT NULL,
  `recommendation_text` text NOT NULL,
  `recommendation_date` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci;

--
-- Dumping data for table `coach_recommendations`
--

INSERT INTO `coach_recommendations` (`id`, `user_id`, `coach_id`, `recommendation_text`, `recommendation_date`) VALUES
(1, 6, 1, 'dadaal ', '2025-07-26 11:24:51'),
(2, 6, 1, 'eeee', '2025-07-26 11:35:50'),
(3, 8, 2, 'gym aad sifiican coloosha u jar ', '2025-07-26 12:33:10'),
(4, 3, 4, 'yes shadari go', '2025-07-26 14:35:46'),
(5, 5, 5, 'please made prediction', '2025-07-27 12:25:44'),
(6, 5, 5, 'cun contooyinka proteinku ku badanyahay sida digirta, hilibka , ukunta , malayga, iyo qudaarta cagaaran ', '2025-07-27 12:28:14');

-- --------------------------------------------------------

--
-- Table structure for table `coach_requests`
--

CREATE TABLE `coach_requests` (
  `id` int(11) NOT NULL,
  `user_id` int(11) NOT NULL,
  `coach_id` int(11) NOT NULL,
  `status` enum('Pending','Approved','Rejected') DEFAULT 'Pending',
  `request_date` timestamp NOT NULL DEFAULT current_timestamp(),
  `response_date` timestamp NULL DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci;

-- --------------------------------------------------------

--
-- Table structure for table `predictions`
--

CREATE TABLE `predictions` (
  `id` int(11) NOT NULL,
  `user_id` int(11) DEFAULT NULL,
  `name` varchar(100) NOT NULL,
  `age` int(11) NOT NULL,
  `gender` varchar(10) NOT NULL,
  `weight_kg` decimal(5,2) NOT NULL,
  `height_cm` decimal(5,2) NOT NULL,
  `bmi` decimal(4,2) NOT NULL,
  `bmi_category` varchar(50) NOT NULL,
  `existing_conditions` varchar(255) NOT NULL,
  `food_preferences` varchar(255) NOT NULL,
  `exercise_level` varchar(255) NOT NULL,
  `dietary_habits` varchar(255) NOT NULL,
  `weight_goal` varchar(50) NOT NULL,
  `predicted_diet` varchar(255) NOT NULL,
  `timestamp` datetime DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci;

--
-- Dumping data for table `predictions`
--

INSERT INTO `predictions` (`id`, `user_id`, `name`, `age`, `gender`, `weight_kg`, `height_cm`, `bmi`, `bmi_category`, `existing_conditions`, `food_preferences`, `exercise_level`, `dietary_habits`, `weight_goal`, `predicted_diet`, `timestamp`) VALUES
(1, NULL, 'shaadari', 30, 'Male', 79.00, 160.00, 30.86, 'Obesity', 'None', 'Vegetarian', 'Sedentary', 'Irregular Meals', 'Weight Loss', 'Caloric Deficit, High-Protein Diet', '2025-05-30 09:24:48'),
(2, 3, 'bakar shaadari', 29, 'Male', 45.00, 160.00, 17.58, 'Underweight', 'None', 'Vegetarian', 'Sedentary', 'Emotional Eating', 'Weight Gain', 'Caloric Deficit, High-Protein Diet', '2025-05-30 09:46:17'),
(3, 3, 'nuurto cali', 29, 'Male', 45.00, 160.00, 17.58, 'Underweight', 'Heart Disease', 'Pescatarian', 'Very Active', 'Emotional Eating', 'Weight Gain', 'Balanced Vegetarian Diet', '2025-05-30 12:03:49'),
(4, 3, 'nuurto cali', 29, 'Male', 60.00, 160.00, 23.44, 'Normal weight', 'Diabetes', 'Non-Vegetarian', 'Very Active', 'Regular Meals', 'Weight Maintenance', 'General Balanced Diet', '2025-05-30 12:12:11'),
(5, 3, 'xasan geedi', 67, 'Female', 120.00, 120.00, 83.33, 'Obesity', 'Heart Disease', 'Paleo', 'Sedentary', 'Irregular Meals', 'Weight Loss', 'Weight Loss Diet (High Protein, Low Sugar)', '2025-05-30 12:16:52'),
(6, 4, 'test', 34, 'Male', 70.00, 160.00, 27.34, 'Overweight', 'None', 'Non-Vegetarian', 'Lightly Active', 'Irregular Meals', 'Weight Loss', 'Caloric Deficit, High-Protein Diet', '2025-05-30 14:25:06'),
(7, 3, 'Abubakar Abdikarim Hussain', 30, 'Male', 78.00, 160.00, 30.47, 'Obesity', 'None', 'Keto', 'Sedentary', 'Regular Meals', 'Weight Loss', 'Caloric Deficit, High-Protein Diet', '2025-06-02 21:55:24'),
(8, 3, 'fahmo', 21, 'Female', 52.00, 164.00, 19.33, 'Normal weight', 'None', 'Pescatarian', 'Sedentary', 'Emotional Eating', 'Weight Maintenance', 'Caloric Deficit, High-Protein Diet', '2025-06-07 21:03:34'),
(9, 3, 'test', 67, 'Male', 190.00, 160.00, 74.22, 'Obesity', 'Heart Disease', 'Pescatarian', 'Lightly Active', 'Snacking', 'Weight Loss', 'Weight Loss Diet (High Protein, Low Sugar)', '2025-06-26 18:05:34'),
(10, 3, 'test', 67, 'Male', 190.00, 160.00, 74.22, 'Obesity', 'Heart Disease', 'Pescatarian', 'Lightly Active', 'Snacking', 'Weight Loss', 'Weight Loss Diet (High Protein, Low Sugar)', '2025-06-26 18:18:05'),
(11, 3, 'siyaad abuukar ahmed', 20, 'Male', 46.00, 154.00, 19.40, 'Normal weight', 'None', 'Vegetarian', 'Very Active', 'Emotional Eating', 'Weight Maintenance', 'Caloric Deficit, High-Protein Diet', '2025-06-26 18:23:44'),
(12, 3, 'Abdishakur', 29, 'Male', 70.00, 160.00, 27.34, 'Overweight', 'Diabetes', 'Non-Vegetarian', 'Lightly Active', 'Snacking', 'Weight Loss', 'General Balanced Diet', '2025-07-14 17:34:11'),
(13, 6, 'koriye', 56, 'Male', 89.00, 167.00, 31.91, 'Obesity', 'Diabetes', 'Non-Vegetarian', 'Sedentary', 'Regular Meals', 'Weight Loss', 'Weight Loss Diet (High Protein, Low Sugar)', '2025-07-26 14:17:40'),
(14, 1, 'yyy', 66, 'Female', 66.00, 66.00, 99.99, 'Obesity', 'Diabetes', 'Keto', 'Lightly Active', 'Emotional Eating', 'Weight Loss', 'Low-Carb, High-Fiber Diet', '2025-07-26 14:54:58'),
(15, 8, 'geedi cali ahmed', 26, 'Male', 70.00, 157.00, 28.40, 'Overweight', 'None', 'Vegetarian', 'Sedentary', 'Snacking', 'Weight Loss', 'Caloric Deficit, High-Protein Diet', '2025-07-26 15:32:14'),
(16, 7, 'xxxx', 45, 'Male', 67.00, 160.00, 26.17, 'Overweight', 'Diabetes', 'Pescatarian', 'Lightly Active', 'Regular Meals', 'Weight Loss', 'Balanced Vegetarian Diet', '2025-07-26 16:51:10'),
(17, 3, 'abdinor', 27, 'Male', 78.00, 170.00, 26.99, 'Overweight', 'Hypertension', 'Keto', 'Lightly Active', 'Snacking', 'Weight Loss', 'Low-Sodium, High-Potassium Diet', '2025-07-26 17:32:51'),
(18, 9, 'ahmed wali', 35, 'Male', 70.00, 180.00, 21.60, 'Normal weight', 'Heart Disease', 'Non-Vegetarian', 'Lightly Active', 'Snacking', 'Weight Maintenance', 'General Balanced Diet', '2025-07-26 17:38:47'),
(19, 5, 'abdi cali', 34, 'Male', 45.00, 180.00, 13.89, 'Underweight', 'Heart Disease', 'Keto', 'Moderately Active', 'Irregular Meals', 'Weight Gain', 'General Balanced Diet', '2025-07-27 15:27:09');

-- --------------------------------------------------------

--
-- Table structure for table `users`
--

CREATE TABLE `users` (
  `id` int(11) NOT NULL,
  `username` varchar(20) NOT NULL,
  `password_hash` varchar(255) NOT NULL,
  `coach_id` int(11) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci;

--
-- Dumping data for table `users`
--

INSERT INTO `users` (`id`, `username`, `password_hash`, `coach_id`) VALUES
(1, 'Test1', 'scrypt:32768:8:1$5PqAlHQh9DvT80cb$eb3a40b18af09d03ac8d1c881e6f4f190f42a945e08bb27a87fb641d2f11da1f79941400c1d57d424fd3d650d6ea8ed1ba533eb2b3230a4712318deb214c3454', 2),
(3, 'shaadari', 'scrypt:32768:8:1$WbJQNAXQoRMMQtZa$95c28a2f78e45847a4318dc9ad28fb3a7adaf3d192f12f5262634d97394dd59f3ef960ce240ce7c6174758649252cd62963acd81155dbaa132ff8fcb48a56957', 4),
(4, 'op', 'scrypt:32768:8:1$Iv1Rb8Zj5xjGUM4k$3d51af576d780661feaffc9e97668043c11e302ac0fb9670a9ec6badc26b4612ac1854ebd1658936db7778ed4ee5808c1d741da9315aca99e8ebc57ae9a74e1e', 2),
(5, 'abdi', 'scrypt:32768:8:1$zVtxJb3gPlNHIOTJ$4aa988557b1a633bf027c7a5e3e90acf7571a743ab6b50b69bce02b08e6b282c2182a49751cca55cced3eab8f2453f29c41bbe7e796281a4330580526897c272', 5),
(6, 'laylo', 'scrypt:32768:8:1$gKewOtBp7P3k6Z5H$b48283f17b1e8155d1aa3d8a04227fa0ea8f73d62f5a8c23187f165d877c4c638015477f39c0e95b63c4d876b2cee7e0dde2e27c9619d481fcceeef578cfdc1a', 1),
(7, 'xxx', 'scrypt:32768:8:1$i1Zkoljs6QFllU2i$1d1503f5075cae91d26b1a53faed70a2263ab9cd8e511eb49b632c0ac956048ad133d5e98bfd22ea812aae788d8176dead8ba7f0776dd3c7f201b55aa736c359', NULL),
(8, 'geedi', 'scrypt:32768:8:1$66i1NKGw6ynvMghD$53eedfb139bd9de905b3590fbce77ef9560a22845c93202689221f2a5968bd3411195f6357cde719321227128384ca1060c9eb5fa3be73c3d7faa8ac7775dda7', 3),
(9, 'ahmed wali', 'scrypt:32768:8:1$u6YiS76D2RJBi9PS$7fa3dbf7a6453be610d5001ae625f9af9536662af2a5f5acbb884899836a8f16661ebe31b6736e021d7588c2d962d0762a7e2a9703ac2f3d3d63197db9d57732', 4);

--
-- Indexes for dumped tables
--

--
-- Indexes for table `admins`
--
ALTER TABLE `admins`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `username` (`username`);

--
-- Indexes for table `coaches`
--
ALTER TABLE `coaches`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `username` (`username`);

--
-- Indexes for table `coach_recommendations`
--
ALTER TABLE `coach_recommendations`
  ADD PRIMARY KEY (`id`),
  ADD KEY `user_id` (`user_id`),
  ADD KEY `coach_id` (`coach_id`);

--
-- Indexes for table `coach_requests`
--
ALTER TABLE `coach_requests`
  ADD PRIMARY KEY (`id`),
  ADD KEY `user_id` (`user_id`),
  ADD KEY `coach_id` (`coach_id`);

--
-- Indexes for table `predictions`
--
ALTER TABLE `predictions`
  ADD PRIMARY KEY (`id`),
  ADD KEY `user_id` (`user_id`);

--
-- Indexes for table `users`
--
ALTER TABLE `users`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `username` (`username`),
  ADD KEY `fk_coach` (`coach_id`);

--
-- AUTO_INCREMENT for dumped tables
--

--
-- AUTO_INCREMENT for table `admins`
--
ALTER TABLE `admins`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=2;

--
-- AUTO_INCREMENT for table `coaches`
--
ALTER TABLE `coaches`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=6;

--
-- AUTO_INCREMENT for table `coach_recommendations`
--
ALTER TABLE `coach_recommendations`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=7;

--
-- AUTO_INCREMENT for table `coach_requests`
--
ALTER TABLE `coach_requests`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT for table `predictions`
--
ALTER TABLE `predictions`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=20;

--
-- AUTO_INCREMENT for table `users`
--
ALTER TABLE `users`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=10;

--
-- Constraints for dumped tables
--

--
-- Constraints for table `coach_recommendations`
--
ALTER TABLE `coach_recommendations`
  ADD CONSTRAINT `coach_recommendations_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE,
  ADD CONSTRAINT `coach_recommendations_ibfk_2` FOREIGN KEY (`coach_id`) REFERENCES `coaches` (`id`) ON DELETE CASCADE;

--
-- Constraints for table `coach_requests`
--
ALTER TABLE `coach_requests`
  ADD CONSTRAINT `coach_requests_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE,
  ADD CONSTRAINT `coach_requests_ibfk_2` FOREIGN KEY (`coach_id`) REFERENCES `coaches` (`id`) ON DELETE CASCADE;

--
-- Constraints for table `predictions`
--
ALTER TABLE `predictions`
  ADD CONSTRAINT `predictions_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`);

--
-- Constraints for table `users`
--
ALTER TABLE `users`
  ADD CONSTRAINT `fk_coach` FOREIGN KEY (`coach_id`) REFERENCES `coaches` (`id`) ON DELETE SET NULL;
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
