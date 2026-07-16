import React from 'react';
import ReactDOM from 'react-dom/client';
import './index.css';
import App from './App';
import reportWebVitals from './reportWebVitals';

import  {createBrowserRouter, RouterProvider} from "react-router-dom";

import { HomePg } from './pages/HomePg';
import { Crops } from './pages/Crops';
import { PricePrediction } from './pages/PricePrediction';

const router = createBrowserRouter([
  {
    path: '/',
    element: <HomePg/>,
    errorElement: <div>404 Not Found</div>
  },
  {
    path: '/crops',
    element: <Crops/>
  },
  {
    path: '/prediction',
    element: <PricePrediction/>
  }
])

const root = ReactDOM.createRoot(document.getElementById('root'));
root.render(
  <React.StrictMode>
    <RouterProvider router={router}/>
  </React.StrictMode>
);

// If you want to start measuring performance in your app, pass a function
// to log results (for example: reportWebVitals(console.log))
// or send to an analytics endpoint. Learn more: https://bit.ly/CRA-vitals
reportWebVitals();
