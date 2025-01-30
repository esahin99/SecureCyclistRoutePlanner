# Use an official Node.js base image
FROM node:16

# Set the working directory
WORKDIR /app

# Copy package.json and package-lock.json
COPY package*.json ./

# Install Node.js dependencies
RUN npm install --legacy-peer-deps


# Copy the rest of the application files
COPY . .

# Ensure webpack is installed globally
RUN npm install -g webpack webpack-cli

# Expose the port your app runs on
EXPOSE 3000

# Command to start the frontend application
CMD ["npm", "start"]
