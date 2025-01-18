# Use an official Node.js base image
FROM node:16

# Set the working directory
WORKDIR /app

# Copy package.json and package-lock.json (if available)
COPY package*.json ./

# Install Node.js dependencies
RUN npm install

# Copy the rest of the application files
COPY . .

# Expose the port your app runs on (default for React apps is 3000)
EXPOSE 3000

# Command to start the frontend application
CMD ["npm", "start"]
