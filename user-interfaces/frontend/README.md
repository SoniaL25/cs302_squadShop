**Setting up**

`git clone https://gitlab.com/cs302-2025/g4-team7/user-interfaces/frontend.git`
`cd frontend`

**Run Client locally**

`cd client`
`npm install`
`npm start`

**Run the GraphQL Server**

`cd ../server`
`npm install`
`node index.js`

**Docker Deployment**
#Client
`cd client`
`docker build -t squadshop-client .`
`docker run -p 80:80 squadshop-client`

#Server
`cd ../server`
`docker build -t squadshop-server .`
`docker run -p 4000:4000 squadshop-server`


Whenever you make code changes to your React frontend, you’ll need to:

Rebuild the production bundle

cd client
npm run build


Sync the new build to S3 (overwrite old files)
aws s3 sync build/ s3://squadshop-frontend --delete
That’s it — your live site will update instantly at