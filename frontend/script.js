// Global variables
let selectedFile = null;
let originalFileSize = 0;

// Get DOM elements
const imageInput = document.getElementById('imageInput');
const fileName = document.getElementById('fileName');
const processingOption = document.getElementById('processingOption');
const uploadBtn = document.getElementById('uploadBtn');
const loadingMessage = document.getElementById('loadingMessage');
const resultSection = document.getElementById('resultSection');
const uploadSection = document.querySelector('.upload-section');
const resetBtn = document.getElementById('resetBtn');

// Event Listeners
imageInput.addEventListener('change', handleFileSelect);
uploadBtn.addEventListener('click', handleUpload);
resetBtn.addEventListener('click', resetForm);

// Handle file selection
function handleFileSelect(event) {
    const file = event.target.files[0];
    
    if (file) {
        // Check if file is an image
        if (!file.type.startsWith('image/')) {
            alert('Please select a valid image file');
            imageInput.value = '';
            return;
        }
        
        selectedFile = file;
        originalFileSize = file.size;
        fileName.textContent = `Selected: ${file.name}`;
        uploadBtn.disabled = false;
    } else {
        selectedFile = null;
        fileName.textContent = '';
        uploadBtn.disabled = true;
    }
}

// Handle upload and process
async function handleUpload() {
    if (!selectedFile) {
        alert('Please select an image first');
        return;
    }
    
    // Get selected processing option
    const option = processingOption.value;
    
    // Create FormData
    const formData = new FormData();
    formData.append('image', selectedFile);
    formData.append('operation', option);
    
    try {
        // Show loading state
        uploadSection.classList.add('hidden');
        loadingMessage.classList.remove('hidden');
        resultSection.classList.add('hidden');
        
        // Send request to backend
        const response = await fetch('/upload', {
            method: 'POST',
            body: formData
        });
        
        if (!response.ok) {
            throw new Error(`Server error: ${response.status}`);
        }
        
        // Parse response
        const result = await response.json();
        
        // Display results
        displayResults(result);
        
    } catch (error) {
        console.error('Upload error:', error);
        alert(`Failed to process image: ${error.message}\n\nPlease ensure the backend server is running.`);
        
        // Reset to upload section
        loadingMessage.classList.add('hidden');
        uploadSection.classList.remove('hidden');
    }
}

// Display processing results
function displayResults(data) {
    // Hide loading, show results
    loadingMessage.classList.add('hidden');
    resultSection.classList.remove('hidden');
    
    // Update metadata
    document.getElementById('imageName').textContent = data.imageName || selectedFile.name;
    document.getElementById('originalSize').textContent = formatFileSize(originalFileSize);
    
    // Handle processed size
    if (data.processedSize) {
        document.getElementById('processedSize').textContent = formatFileSize(data.processedSize);
    } else {
        document.getElementById('processedSize').textContent = 'N/A';
    }
    
    // Display processed image
    const processedImage = document.getElementById('processedImage');
    
    if (data.processedImageUrl) {
        // If backend returns URL
        processedImage.src = data.processedImageUrl;
    } else if (data.processedImage) {
        // If backend returns base64
        processedImage.src = `data:image/png;base64,${data.processedImage}`;
    } else if (data.imageUrl) {
        // Alternative field name
        processedImage.src = data.imageUrl;
    } else {
        // Fallback: show original image
        const reader = new FileReader();
        reader.onload = function(e) {
            processedImage.src = e.target.result;
        };
        reader.readAsDataURL(selectedFile);
    }
}

// Format file size to readable format
function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    
    return Math.round((bytes / Math.pow(k, i)) * 100) / 100 + ' ' + sizes[i];
}

// Reset form to initial state
function resetForm() {
    // Clear form
    imageInput.value = '';
    selectedFile = null;
    originalFileSize = 0;
    fileName.textContent = '';
    uploadBtn.disabled = true;
    processingOption.selectedIndex = 0;
    
    // Reset view
    uploadSection.classList.remove('hidden');
    loadingMessage.classList.add('hidden');
    resultSection.classList.add('hidden');
    
    // Clear result data
    document.getElementById('imageName').textContent = '-';
    document.getElementById('originalSize').textContent = '-';
    document.getElementById('processedSize').textContent = '-';
    document.getElementById('processedImage').src = '';
}

// Disable upload button initially
uploadBtn.disabled = true;
