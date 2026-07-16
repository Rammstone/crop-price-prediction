import { useState } from 'react';
import { Header } from '../components/Header';
import './PricePrediction.css';

import axios from 'axios';
import Loader from '../components/Loader';

let time = 0;
let crop_selected = "null";

export function PricePrediction(){

    const [prediction, predictionStatus] = useState(null);
    const [isLoading, setIsLoading] = useState(false);

    const formSubmition = async(event) => {
        event.preventDefault();

        setIsLoading(true);

        crop_selected = document.getElementById("crop").value;
        time = document.getElementById("time").value;

        const user_info = {choice: crop_selected, time: time}
        console.log(user_info)

        await axios
            .post("http://localhost:5000/price", user_info,{
                headers:{
                    "Content-Type": "application/json"
                }
            })
            .then((response) => {
                setIsLoading(false);
                const predicted_price = (response.data.price);
                console.log("Predicted price: ", predicted_price);

                predictionStatus(predicted_price);
                console.log(predicted_price);
            })
    }

    return(
        <>
            <Header/>
            <div id="PredictionPg">
                <div class="container">
                    <h1>Crop Price Predictor</h1>
                    {prediction === null ? ( isLoading === false ? (
                        <>
                        <form id="priceForm" className="form">
                            <label htmlFor="crop">Crop Name</label>
                            <select id="crop" required>
                                <option value="">Select Crop</option>
                                <option value="wheat">Wheat</option>
                                <option value="coffee">Arabica Coffee</option>
                                <option value="soybean">Soybean</option>
                                <option value="corn">Corn</option>
                                <option value="cotton">Cotton</option>
                                <option value="oats">Oats</option>
                                <option value="other">Other</option>
                            </select>

                            <label htmlFor="time">Time</label>
                            <input type="number" id="time" placeholder="In days" required />
                        </form>
                        <button type="button" onClick={formSubmition}>Predict Price</button>
                        </> 
                    ): <Loader/>) : (  
                        // UI after prediction is available
                        <>
                            <h2>The expected price of {crop_selected} in {time} days is : {prediction} rupees per kg</h2>
                            <button onClick={() => predictionStatus(null)}>Try Again</button>
                        </>
                    )}
                </div>
            </div>
        </>
)}