#pragma once
// Existing stop IDs stay stable. The outer walk follows the video in travel order.
namespace index8 {
inline constexpr int locations[]={0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,57,69,79,60,67,56,18,19,21,22,23,24,25,68,70,71,72,73,74,75,76,77,78,80,81,82,83,41,84,91,92,93,94};
inline constexpr int categories=4;
inline constexpr int perimeter[]={49,50,47,48};
inline constexpr int classrooms[]={24,25,13,26,27,28,29,30};
struct Restroom{int destination,place,floor;bool opposed;float x,z;};
inline constexpr Restroom facilities[]={
 {31,68,1,true,48.136000f,-57.659000f}, // N1
 {19,69,2,true,47.993000f,-57.660000f}, // N2
 {32,70,3,false,47.993000f,-56.538000f}, // N3
 {33,71,4,false,47.993000f,-56.538000f}, // N4
 {34,72,5,false,47.993000f,-56.538000f}, // N5
 {35,73,1,false,22.000000f,-12.036000f}, // C1
 {36,74,2,true,45.960000f,-13.160000f}, // C2
 {37,75,3,true,45.960000f,-13.160000f}, // C3
 {38,76,4,false,45.960000f,-12.038000f}, // C4
 {39,77,5,false,45.960000f,-12.038000f}, // C5
 {40,78,1,false,25.430000f,34.300000f}, // S1
 {20,79,2,false,25.430000f,34.300000f}, // S2
 {41,80,3,true,24.308000f,34.300000f}, // S3
 {42,81,4,true,24.308000f,34.300000f}, // S4
 {43,82,5,false,25.430000f,34.300000f}, // S5
 {44,83,6,false,25.430000f,34.300000f}, // S6
};
inline constexpr int action=100,goOn=100,exitApp=101,teleport=102,guide=103,category=104;
static_assert(std::size(locations)==walk7::Body::destinations);
}
