document.addEventListener('DOMContentLoaded', () => {
    const authForm = document.getElementById('auth-form');
    const signupForm = document.getElementById('signup-form');
    const alertContainer = document.getElementById('alert-container');
    const dietForm = document.getElementById('diet-form');
    const fileInput = document.getElementById('file-input');
    const imagePreview = document.getElementById('image-preview');
    const uploadStatus = document.getElementById('upload-status');
    const imageUploadSection = document.getElementById('image-upload-section');
    const uploadedImageContainer = document.getElementById('uploaded-image-container');
    const uploadedImage = document.getElementById('uploaded-image');
    const bodyAnalysis = document.getElementById('body-analysis');
    const submitBtn = document.getElementById('submit-btn');
    const loading = document.getElementById('loading');
    const dietPlan = document.getElementById('diet-plan');
    const dietText = document.getElementById('diet-text');
    const workoutText = document.getElementById('workout-text');
    const planSummary = document.querySelector('#diet-plan #plan-summary');
    const bmiDisplay = document.getElementById('bmi-display');
    const bmiCategory = document.getElementById('bmi-category');
    const weightInput = document.getElementById('weight');
    const heightInput = document.getElementById('height');
    const bmiInput = document.getElementById('bmi');
    const userInfo = document.getElementById('user-info');
    const usernameSpan = document.getElementById('username');
    const loginPrompt = document.getElementById('login-prompt');
    const genderInput = document.getElementById('gender');
    let nutritionChart = null;

    // Function to show alerts
    function showAlert(message, type) {
        if (alertContainer) {
            alertContainer.innerHTML = `<div class="alert alert-${type}">${message}</div>`;
            setTimeout(() => {
                alertContainer.innerHTML = '';
            }, 5000);
        } else {
            console.warn('Alert container not found');
            alert(message);
        }
    }

    // Toggle password visibility
    function togglePassword() {
        const passwordInput = document.getElementById('password');
        const toggleButton = document.querySelector('.toggle-password');
        if (passwordInput && toggleButton) {
            if (passwordInput.type === 'password') {
                passwordInput.type = 'text';
                toggleButton.textContent = 'Hide';
            } else {
                passwordInput.type = 'password';
                toggleButton.textContent = 'Show';
            }
        }
    }

    // Expose togglePassword to global scope for onclick
    window.togglePassword = togglePassword;

    // Function to close warning message
    function closeWarning() {
        const warningContainer = document.getElementById('fitness-goal-warning');
        if (warningContainer) {
            warningContainer.style.display = 'none';
        }
    }

    // Expose closeWarning to global scope for onclick
    window.closeWarning = closeWarning;

    // Function to check fitness goal warnings
    function checkFitnessGoalWarning() {
        const fitnessGoal = document.getElementById('fitness_goal').value;
        const warningContainer = document.getElementById('fitness-goal-warning');
        const warningMessage = document.getElementById('warning-message');
        
        // Get current body category from CNN classification or BMI
        let bodyCategory = null;
        
        // First check if we have CNN classification data
        const predictedCategory = document.getElementById('predicted-category');
        if (predictedCategory && predictedCategory.textContent !== '-') {
            bodyCategory = predictedCategory.textContent.toLowerCase();
        } else {
            // Fallback to BMI-based category
            const bmiCategory = document.getElementById('bmi-category');
            if (bmiCategory && bmiCategory.textContent !== '-') {
                const bmiText = bmiCategory.textContent.toLowerCase();
                if (bmiText.includes('underweight')) {
                    bodyCategory = 'underweight';
                } else if (bmiText.includes('overweight') || bmiText.includes('obese')) {
                    bodyCategory = 'overweight';
                } else {
                    bodyCategory = 'normal';
                }
            }
        }
        
        // Check for warnings
        if (bodyCategory && fitnessGoal) {
            let warning = null;
            
            if (bodyCategory === 'underweight' && (fitnessGoal === 'Weight Loss' || fitnessGoal === 'Just Fat Loss')) {
                warning = "You are underweight, so weight loss is not advised. Consider focusing on healthy weight gain or muscle building instead.";
            } else if (bodyCategory === 'overweight' && fitnessGoal === 'Weight Gain') {
                warning = "Since you are already overweight, weight gain is not recommended. Focusing on a healthy balance will benefit you more.";
            }
            
            if (warning) {
                warningMessage.textContent = warning;
                warningContainer.style.display = 'block';
            } else {
                warningContainer.style.display = 'none';
            }
        } else {
            warningContainer.style.display = 'none';
        }
    }

    // Add event listener for fitness goal changes
    const fitnessGoalSelect = document.getElementById('fitness_goal');
    if (fitnessGoalSelect) {
        fitnessGoalSelect.addEventListener('change', checkFitnessGoalWarning);
    }

    // Handle signup form submission
    if (signupForm) {
        signupForm.addEventListener('submit', (e) => {
            e.preventDefault();
            const username = document.getElementById('username').value;
            const password = document.getElementById('password').value;
            const email = document.getElementById('email').value;
            const submitBtn = document.getElementById('submit-btn');

            submitBtn.disabled = true;
            submitBtn.textContent = 'Signing up...';

            fetch('/signup', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ username, password, email })
            })
                .then(response => response.json())
                .then(data => {
                    submitBtn.disabled = false;
                    submitBtn.textContent = 'Sign Up';
                    if (data.success) {
                        showAlert('Sign up successful! Please log in.', 'success');
                        setTimeout(() => {
                            window.location.href = '/login';
                        }, 2000);
                    } else {
                        showAlert(data.message || 'Error signing up. Please try again.', 'error');
                    }
                })
                .catch(error => {
                    submitBtn.disabled = false;
                    submitBtn.textContent = 'Sign Up';
                    showAlert('Error signing up. Please try again.', 'error');
                    console.error('Error:', error);
                });
        });
    }

    // Handle login form submission
    if (authForm) {
        authForm.addEventListener('submit', (e) => {
            e.preventDefault();
            const username = document.getElementById('username').value;
            const password = document.getElementById('password').value;
            const submitBtn = document.getElementById('submit-btn');

            submitBtn.disabled = true;
            submitBtn.textContent = 'Logging in...';

            fetch('/login', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ username, password })
            })
                .then(response => response.json())
                .then(data => {
                    submitBtn.disabled = false;
                    submitBtn.textContent = 'Login';
                    if (data.success) {
                        sessionStorage.setItem('username', username);
                        window.location.href = '/';
                    } else {
                        showAlert(data.message || 'Invalid username or password.', 'error');
                    }
                })
                .catch(error => {
                    submitBtn.disabled = false;
                    submitBtn.textContent = 'Login';
                    showAlert('Error logging in. Please try again.', 'error');
                    console.error('Error:', error);
                });
        });
    }

    // Handle main page logic
    if (dietForm) {
        // Check authentication status
        fetch('/check_auth')
            .then(response => response.json())
            .then(data => {
                if (data.authenticated) {
                    dietForm.style.display = 'block';
                    userInfo.style.display = 'block';
                    usernameSpan.textContent = sessionStorage.getItem('username') || 'User';
                    loginPrompt.style.display = 'none';
                } else {
                    loginPrompt.style.display = 'block';
                    window.location.href = '/login';
                }
            });

        // Load model accuracy
        fetch('/model-accuracy')
            .then(response => response.json())
            .then(data => {
                if (typeof CountUp !== 'undefined') {
                    new CountUp('calorie-accuracy', data.calorie_accuracy, { duration: 2 }).start();
                    new CountUp('duration-accuracy', data.duration_accuracy, { duration: 2 }).start();
                    new CountUp('cnn-accuracy', data.cnn_accuracy, { duration: 2 }).start();
                } else {
                    console.warn('CountUp.js not loaded, using fallback');
                    document.getElementById('calorie-accuracy').textContent = data.calorie_accuracy + '%';
                    document.getElementById('duration-accuracy').textContent = data.duration_accuracy + '%';
                    document.getElementById('cnn-accuracy').textContent = data.cnn_accuracy + '%';
                }
            })
            .catch(error => {
                console.error('Error loading model accuracy:', error);
                showAlert('Error loading model accuracy.', 'error');
            });

        // BMI Calculation
        function calculateBMI() {
            const weight = parseFloat(weightInput.value);
            const height = parseFloat(heightInput.value);
            if (weight && height) {
                const heightMeters = height * 0.3048; // Convert feet to meters
                const bmi = weight / (heightMeters * heightMeters);
                bmiInput.value = bmi.toFixed(2);
                bmiDisplay.style.display = 'block';
                bmiCategory.textContent = getBMICategory(bmi);
                
                // Check for fitness goal warnings after BMI calculation
                checkFitnessGoalWarning();
            } else {
                bmiInput.value = '';
                bmiDisplay.style.display = 'none';
            }
        }

        function getBMICategory(bmi) {
            if (bmi < 18.5) return 'Underweight';
            if (bmi < 25) return 'Normal';
            if (bmi < 30) return 'Overweight';
            return 'Obese';
        }

        weightInput.addEventListener('input', calculateBMI);
        heightInput.addEventListener('input', calculateBMI);

        // Add note about gender selection
        if (genderInput) {
            const genderNote = document.createElement('p');
            genderNote.className = 'text-sm text-gray-600';
            genderNote.textContent = 'Gender selection is for reference only and does not affect image analysis.';
            genderInput.parentElement.appendChild(genderNote);
        }

        // Image upload preview
        // Image upload to server
        fileInput.addEventListener('change', () => {
            const file = fileInput.files[0];
            if (file) {
                // Create preview of selected image
                const reader = new FileReader();
                reader.onload = (e) => {
                    imagePreview.src = e.target.result;
                    imagePreview.style.display = 'block';
                    imagePreview.style.maxWidth = '300px';
                    imagePreview.style.maxHeight = '300px';
                    imagePreview.style.borderRadius = '12px';
                    imagePreview.style.marginTop = '20px';
                    imagePreview.style.boxShadow = '0 6px 16px rgba(0, 0, 0, 0.15)';
                };
                reader.readAsDataURL(file);
                
                // Check if BMI is calculated first
                const weight = parseFloat(document.getElementById('weight').value);
                const height = parseFloat(document.getElementById('height').value);
                
                if (!weight || !height) {
                    uploadStatus.textContent = 'Please enter your weight and height first to calculate BMI for validation.';
                    uploadStatus.className = 'alert alert-error';
                    imagePreview.style.display = 'none';
                    return;
                }
                
                const formData = new FormData();
                formData.append('file', file);
                formData.append('gender', document.getElementById('gender').value);
                
                // Get BMI category for validation
                const bmiCategory = document.getElementById('bmi-category').textContent;
                if (bmiCategory && bmiCategory !== '-') {
                    formData.append('bmi_category', bmiCategory);
                }

                uploadStatus.textContent = 'Uploading and analyzing image...';
                uploadStatus.className = '';

                fetch('/upload-image', {
                    method: 'POST',
                    body: formData
                })
                    .then(response => {
                        console.log('Response status:', response.status);
                        return response.json();
                    })
                    .then(data => {
                        console.log('Received data:', JSON.stringify(data, null, 2));
                        if (data.error) {
                            // Show the actual backend error message
                            uploadStatus.textContent = data.error;
                            
                            // Apply specific styling for DataMismatch errors
                            if (data.error.includes('DataMismatch')) {
                                uploadStatus.className = 'alert data-mismatch-error';
                            } else {
                                uploadStatus.className = 'alert alert-error';
                            }
                            
                            imagePreview.style.display = 'none';
                            
                            // Disable submit button for any error
                            if (submitBtn) submitBtn.disabled = true;
                            
                            // Hide body analysis section if there's an error
                            bodyAnalysis.style.display = 'none';
                            uploadedImageContainer.style.display = 'none';
                            
                            // Show upload section again for retry
                            imageUploadSection.style.display = 'block';
                        } else {
                            // Validate response data
                            if (!data.body_fat_percentage || !data.muscle_mass_percentage || !data.fitness_level || !data.confidence) {
                                console.error('Incomplete response data:', data);
                                uploadStatus.textContent = 'Incomplete analysis data received. Please try again.';
                                uploadStatus.className = 'alert alert-error';
                                if (submitBtn) submitBtn.disabled = true;
                                return;
                            }
                            // If analysis is successful, enable the button
                            if (submitBtn) submitBtn.disabled = false;

                            uploadStatus.textContent = 'Image analyzed successfully!';
                            uploadStatus.className = 'alert alert-success';

                            // Hide upload section and show uploaded image
                            imageUploadSection.style.display = 'none';
                            uploadedImage.src = imagePreview.src;
                            uploadedImageContainer.style.display = 'block';

                            // Show and update body analysis
                            bodyAnalysis.style.display = 'block';
                            
                            // Update CNN Classification Results
                            if (data.cnn_classification) {
                                const cnnData = data.cnn_classification;
                                
                                // Update predicted category
                                document.getElementById('predicted-category').textContent = 
                                    cnnData.predicted_category.charAt(0).toUpperCase() + cnnData.predicted_category.slice(1);
                                
                                // Update confidence
                                document.getElementById('cnn-confidence').textContent = cnnData.confidence + '%';
                                
                                // Update probability bars
                                if (cnnData.classification_details) {
                                    const details = cnnData.classification_details;
                                    
                                    // Normal probability
                                    const normalProb = details.normal_probability;
                                    document.getElementById('normal-prob-fill').style.width = normalProb + '%';
                                    document.getElementById('normal-prob-value').textContent = normalProb + '%';
                                    
                                    // Overweight probability
                                    const overweightProb = details.overweight_probability;
                                    document.getElementById('overweight-prob-fill').style.width = overweightProb + '%';
                                    document.getElementById('overweight-prob-value').textContent = overweightProb + '%';
                                    
                                    // Underweight probability
                                    const underweightProb = details.underweight_probability;
                                    document.getElementById('underweight-prob-fill').style.width = underweightProb + '%';
                                    document.getElementById('underweight-prob-value').textContent = underweightProb + '%';
                                }
                                
                                // Check for fitness goal warnings after CNN classification
                                checkFitnessGoalWarning();
                            }
                            
                            try {
                                if (typeof CountUp !== 'undefined') {
                                    new CountUp('body-fat', data.body_fat_percentage, { duration: 2, suffix: '%' }).start();
                                    new CountUp('muscle-mass', data.muscle_mass_percentage, { duration: 2, suffix: '%' }).start();
                                    new CountUp('fitness-score', data.fitness_level, { duration: 2 }).start();
                                    new CountUp('analysis-confidence', data.confidence, { duration: 2, suffix: '%' }).start();
                                } else {
                                    console.warn('CountUp.js not loaded, using fallback');
                                    document.getElementById('body-fat').textContent = data.body_fat_percentage.toFixed(1) + '%';
                                    document.getElementById('muscle-mass').textContent = data.muscle_mass_percentage.toFixed(1) + '%';
                                    document.getElementById('fitness-score').textContent = data.fitness_level;
                                    document.getElementById('analysis-confidence').textContent = data.confidence.toFixed(1) + '%';
                                }
                            } catch (error) {
                                console.error('Error displaying analysis results:', error);
                                showAlert('Error displaying analysis results. Values displayed without animation.', 'warning');
                                // Fallback to direct DOM updates
                                document.getElementById('body-fat').textContent = data.body_fat_percentage.toFixed(1) + '%';
                                document.getElementById('muscle-mass').textContent = data.muscle_mass_percentage.toFixed(1) + '%';
                                document.getElementById('fitness-score').textContent = data.fitness_level;
                                document.getElementById('analysis-confidence').textContent = data.confidence.toFixed(1) + '%';
                            }
                        }
                    })
                    .catch(error => {
                        console.error('Fetch error:', error);
                        uploadStatus.textContent = 'Error uploading image. Please ensure the file is a valid JPEG or PNG image.';
                        uploadStatus.className = 'alert alert-error';
                        imagePreview.style.display = 'none';
                    });
            }
        });

        // Form submission
        dietForm.addEventListener('submit', (e) => {
            e.preventDefault();
            submitBtn.disabled = true;
            loading.style.display = 'block';

            const formData = {
                name: document.getElementById('name').value,
                gender: document.getElementById('gender').value,
                age: parseInt(document.getElementById('age').value),
                weight: parseFloat(document.getElementById('weight').value),
                height: parseFloat(document.getElementById('height').value),
                fitness_goal: document.getElementById('fitness_goal').value,
                food_style: document.getElementById('food_style').value,
                health_issues: document.getElementById('health_issues').value,
                activity_level: 3 // Default value
            };

            fetch('/predict', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(formData)
            })
                .then(response => {
                    if (!response.ok) {
                        return response.json().then(data => {
                            throw new Error(data.error || 'An error occurred');
                        });
                    }
                    return response.json();
                })
                .then(data => {
                    submitBtn.disabled = false;
                    loading.style.display = 'none';

                    if (data.error) {
                        showAlert(data.error, 'error');
                        return;
                    }

                    // Show fitness goal warning if present
                    const warningContainer = document.getElementById('fitness-goal-warning');
                    const warningMessage = document.getElementById('warning-message');
                    
                    if (data.fitness_goal_warning) {
                        warningMessage.textContent = data.fitness_goal_warning;
                        warningContainer.style.display = 'block';
                    } else {
                        warningContainer.style.display = 'none';
                    }
                    
                    dietPlan.style.display = 'block';
                    dietText.textContent = data.diet_plan;
                    workoutText.textContent = data.workout_text;
                    bmiInput.value = data.bmi;
                    bmiCategory.textContent = getBMICategory(data.bmi);
                    bmiDisplay.style.display = 'block';
                    planSummary.textContent = `Estimated Duration: ${data.duration} days | Calories: ${data.calories} kcal`;

                    // Show accuracy graph for all BMI categories
                    const accuracySection = document.getElementById('accuracy-graph-section');
                    const accuracyCanvas = document.getElementById('accuracy-graph');
                    const accuracyLabel = document.getElementById('accuracy-label');
                    console.log('Accuracy section:', accuracySection);
                    console.log('Accuracy canvas:', accuracyCanvas);
                    console.log('Accuracy label:', accuracyLabel);
                    console.log('data.model_accuracy:', data.model_accuracy);
                    if (accuracySection && accuracyCanvas && accuracyLabel && data.model_accuracy) {
                        accuracySection.style.display = 'block';
                        // Clear previous drawing
                        const ctx = accuracyCanvas.getContext('2d');
                        ctx.clearRect(0, 0, accuracyCanvas.width, accuracyCanvas.height);
                        // Draw background circle
                        ctx.beginPath();
                        ctx.arc(90, 90, 70, 0, 2 * Math.PI);
                        ctx.strokeStyle = '#e5e7eb';
                        ctx.lineWidth = 18;
                        ctx.stroke();
                        // Draw accuracy arc
                        let accuracy = data.model_accuracy;
                        if (typeof accuracy === 'string' && accuracy.endsWith('%')) {
                            accuracy = parseFloat(accuracy);
                        } else {
                            accuracy = parseFloat(accuracy);
                        }
                        const percent = isNaN(accuracy) ? 0 : Math.min(Math.max(accuracy, 0), 100);
                        const endAngle = (percent / 100) * 2 * Math.PI;
                        ctx.beginPath();
                        ctx.arc(90, 90, 70, -0.5 * Math.PI, endAngle - 0.5 * Math.PI);
                        ctx.strokeStyle = '#10b981';
                        ctx.lineWidth = 18;
                        ctx.lineCap = 'round';
                        ctx.stroke();
                        // Draw text
                        ctx.font = 'bold 2rem Inter, Arial, sans-serif';
                        ctx.fillStyle = '#1e293b';
                        ctx.textAlign = 'center';
                        ctx.textBaseline = 'middle';
                        ctx.fillText(percent.toFixed(1) + '%', 90, 90);
                        // Label
                        accuracyLabel.textContent = `Model Accuracy: ${percent.toFixed(1)}%`;
                    }
                    else if (accuracySection) {
                        accuracySection.style.display = 'none';
                    }

                    if (nutritionChart) nutritionChart.destroy();
                    nutritionChart = new Chart(document.getElementById('nutrition-chart'), {
                        type: 'pie',
                        data: {
                            labels: ['Carbs', 'Protein', 'Fat'],
                            datasets: [{
                                data: data.nutrition_data,
                                backgroundColor: ['#10b981', '#3b82f6', '#f59e0b']
                            }]
                        },
                        options: {
                            responsive: true,
                            maintainAspectRatio: false,
                            plugins: {
                                legend: { position: 'bottom' }
                            }
                        }
                    });

                    // Remove downloadPdfBtn logic
                })
                .catch(error => {
                    submitBtn.disabled = false;
                    loading.style.display = 'none';
                    showAlert(error.message || 'Error generating plan', 'error');
                    console.error('Error:', error);
                });
        });

        const downloadPlanBtn = document.getElementById('download-plan-btn');
        if (downloadPlanBtn) {
            downloadPlanBtn.addEventListener('click', async () => {
                try {
                    const response = await fetch('/download-plan');
                    const contentType = response.headers.get('content-type');
                    
                    if (!response.ok) {
                        if (contentType && contentType.includes('application/json')) {
                            const data = await response.json();
                            showAlert(data.error || 'Error downloading plan', 'error');
                        } else {
                            showAlert('Error downloading plan', 'error');
                        }
                        return;
                    }

                    if (contentType && contentType.includes('application/pdf')) {
                        const blob = await response.blob();
                        const url = window.URL.createObjectURL(blob);
                        const a = document.createElement('a');
                        a.href = url;
                        a.download = 'AI_Fitness_Diet_Plan.pdf';
                        document.body.appendChild(a);
                        a.click();
                        window.URL.revokeObjectURL(url);
                        document.body.removeChild(a);
                    } else {
                        showAlert('Invalid response format', 'error');
                    }
                } catch (error) {
                    console.error('Error:', error);
                    showAlert('Error downloading plan', 'error');
                }
            });
        }
    }
});