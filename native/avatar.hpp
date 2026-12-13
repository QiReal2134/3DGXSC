#pragma once
#include "avatar_uniform.hpp"
#include "avatar_aoi.hpp"
#include "avatar_gpt.hpp"

// A reflection needs the person even when the main camera is first-person.
// Use the same pose and material data; do not submit the ball a second time.
inline void makePerson10(const walk7::Body& body,kit7::Sink plain,gpt10::Sink detailed){
    switch(body.avatar){
    case 2:
        if(detailed){
            static thread_local gpt10::Assembly model;
            gpt10::Person person(body,model);
            model.compose(detailed,gpt10::activePieces);
        }
        break;
    case 1:
        if(plain){aoi10::Person person(body,plain);}
        break;
    default:
        if(plain){kit7::Person person(body,plain);}
        break;
    }
}

inline void makeAvatar7(const walk7::Body& body,kit7::Sink plain,gpt10::Sink detailed){
    if(!body.first&&body.lagDist>.92f)makePerson10(body,plain,detailed);
    if(body.room==0&&plain){
        static const kit7::Ball ball;
        ball.draw(body,plain);
    }
}
