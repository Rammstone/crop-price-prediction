import {Header} from '../components/Header';
import { CropSection } from '../components/CropSection';
import { CROP_DATA } from '../data';
import { UpBtn, DownBtn } from '../components/Buttons';
import CoffeeImg from '../images/coffee4.jpg'

import './Crops.css';
import { useState } from 'react';

import { motion, AnimatePresence } from "framer-motion";

export function Crops(){

    let [count, setCount] = useState(0);

    return(
        <>
            <Header/>
                <div class="CropInfo">
                    <UpBtn count={count} setCount={setCount}/>
                    <AnimatePresence mode="wait">
                        <motion.div
                            key={CROP_DATA[count].CropName} // Ensure animation triggers when count changes
                            initial={{ opacity: 0, y: 20 }}
                            animate={{ opacity: 1, y: 0 }}
                            exit={{ opacity: 0, y: -20 }}
                            transition={{ duration: 0.5, ease: "easeInOut" }}
                        >
                            <div id={CROP_DATA[count].CropName} class={CROP_DATA[count].text_side}>
                                    <CropSection Crop={CROP_DATA[count].CropName}>{CROP_DATA[count].Fluctuation_Details}</CropSection>
                                    <img id = "CropImg" src={CROP_DATA[count].imgurl}/>
                                </div>
                            </motion.div>
                    </AnimatePresence>
                    <DownBtn count={count} setCount={setCount} maxlen={CROP_DATA.length}/>
                </div>
        </>

    )
}   